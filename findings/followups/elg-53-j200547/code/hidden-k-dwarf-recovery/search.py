"""ELG-53 moving K-star test. Offline from sufficient statistics, --live for raw data.
Python 3.12+ and albireo a549a772196e6b94a390a1e38336acdc3aa057d0 for --live.
Templates from BOSZ 2024, Meszaros et al. A&A 688 A197, CC BY 4.0.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
import xml.etree.ElementTree as ET
import gzip
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
table = here/"scores.csv"
out = here.parents[1]/"assets"/here.name if here.parent.name == "code" else here
out.mkdir(parents=True, exist_ok=True)
sid = 4299153377290229248
c = 299792.458
# Velocity grid relative to gamma, not relative to the moving giant.
grid = np.arange(-160., 161., 4.)
gamma, K = 39.56615, 10.48353
mg, mw, mk = 1.25, 1.30, .90


def shape(t):
    # Fixed Gaia DR4 astrometric orbit, days TCB since J2017.5
    e, om = .2272794648, np.radians(87.006319)
    M = (t-302.369302)*2*np.pi/1961.600893
    E = M.copy()
    for _ in range(9):
        E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu = np.arctan2(np.sqrt(1-e*e)*np.sin(E), np.cos(E)-e)
    return np.cos(nu+om)+e*np.cos(om)


def build():
    from albireo import gaia_dr4 as ga
    from albireo.grids import air_to_vacuum
    from albireo.library import _bosz_url, _bosz_wave_url, _read_bosz_shard, _BOSZ_FIXED
    raw = ga._datalink_request([sid], ga.EPOCH_SPECTRUM, timeout=1200)
    z = ga.read_epoch_spectra(raw)[sid]
    with TemporaryDirectory() as tmp:
        def get(url):
            target = Path(tmp)/url.split("/")[-1].split("?")[0]
            urlretrieve(url, target)
            return target

        wave = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (wave > 8440) & (wave < 8720)
        v = np.asarray(air_to_vacuum(wave[keep]))
        # DR3 throughput proxy for a G-band flux fraction, no differential extinction.
        xml = get("https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=GAIA/GAIA3.G")
        curve = np.array([[float(d.text) for d in r] for r in ET.parse(xml).iterfind(".//{*}TR")])
        photon = wave*np.interp(wave, *curve.T, left=0., right=0.)*np.gradient(wave)
        colors = []
        models = []
        for temp, lg in [(4750, 2.5), (5000, 4.5), (5250, 4.5)]:
            path = get(_bosz_url(temp, lg, .25, **_BOSZ_FIXED))
            with gzip.open(path,"rt") as stream:
                physical, continuum = np.loadtxt(stream).T
            colors.append(np.median(continuum[(wave>8480)&(wave<8680)])/(physical@photon))
            f, _ = _read_bosz_shard(path, keep)
            models.append(gaussian_filter1d(f-1, 11/(c*np.diff(np.log(v)).mean())))
    np.savetxt(here/"colors.csv", np.c_[[4750,5000,5250],colors],delimiter=",",
               header="Teff,median_RVS_continuum_over_G_photons_relative_units",comments="")
    times = z.obs_time_rv+2455197.5-(2451545+17.5*365.25)
    rows = []
    for i,t in enumerate(times):
        if z.is_contaminated[i]:
            continue
        use = ((z.wave > 8480) & (z.wave < 8680) & np.isfinite(z.flux[i])
               & np.isfinite(z.flux_error[i]) & (z.flux_error[i] > 0))
        w, y, err = z.wave[use], z.flux[i,use], z.flux_error[i,use]

        def model(idx, shift):
            return np.interp(w/(1+shift/c), v, models[idx])

        u = gamma+K*shape(t)
        x = (w-8580)/100
        giant = model(0,u)
        design = np.column_stack([1+x*0, x, x*x, giant, model(0,u+1)-model(0,u-1)])
        Q = np.linalg.qr(design/err[:,None])[0]

        def residual(f):
            r = f/err
            return r-(r@Q)@Q.T

        r = residual(y)
        row = [t, z.deblended_ccds[i]]
        for idx in (1,2):
            signals = np.array([model(idx,gamma+dv) for dv in grid])
            templates = residual(signals)
            score = templates@r
            info = np.sum(templates**2, axis=1)
            # Verify the analytic injection on the pixels, diluting the giant.
            injected = residual(y+.015*(signals-giant))
            assert np.allclose((injected*templates).sum(1)-score,.015*info,atol=1e-8)
            row.extend([*score,*info])
        rows.append(row)
    header = ["t","deblended"]+[f"{p}_{int(x)}" for p in ("S5","I5","S525","I525") for x in grid]
    np.savetxt(table,rows,delimiter=",",fmt="%.9g",header=",".join(header),comments="")


if "--live" in sys.argv:
    build()
data = np.loadtxt(table, delimiter=",", skiprows=1)



def test(strict=False, hot=False):
    a = data[data[:,1] == 0] if strict else data
    t = a[:,0]
    S, I = np.split(a[:,2:],4,axis=1)[2*int(hot):2*int(hot)+2]
    periods = np.geomspace(5,100,96)
    P, cosi, phi = [x.ravel() for x in np.meshgrid(periods, [.125,.375,.625,.875],
                                                    np.arange(12)*np.pi/6,indexing="ij")]
    # Circular hidden WD+K pair. Its center moves opposite to the visible giant.
    amp = (2*np.pi*1.3271244e11*(mw+mk)/(86400*P))**(1/3)*mw/(mw+mk)*np.sqrt(1-cosi**2)
    v = -K*shape(t)[:,None]*mg/(mw+mk)+amp*np.sin(2*np.pi*t[:,None]/P+phi)
    j = np.rint((v-grid[0])/4).astype(int)
    assert j.min() >= 0 and j.max() < len(grid)
    use = np.arange(len(t))[:,None], j
    root = np.sqrt(I[use].sum(0))
    starts = np.r_[0,np.flatnonzero(np.diff(t)>4)+1]
    parts = np.add.reduceat(S[use],starts,axis=0)/root
    signs = 1-2*((np.arange(2**len(starts))[:,None] >> np.arange(len(starts))) & 1)
    score = parts.sum(0)
    best = np.argmax(score)
    # Exact group sign flips under the null, preserving the grid search.
    mx = []
    ratios = []
    for sign in np.array_split(signs,16):
        noise = sign@parts
        mx.extend(noise.max(1))
    p = np.mean(mx >= score[best]-1e-8)
    # At each injected fraction count strict exceedances above the null cutoff.
    colors = np.loadtxt(here/"colors.csv",delimiter=",",skiprows=1)[:,1]
    ratio = colors[2 if hot else 1]/colors[0]
    f_model = .015*ratio/(.985+.015*ratio)
    print("model RVS fraction for 1.5% G", f_model)
    fractions = [0.,.005,.01,f_model,.015,.02,.03,.05,.075,.10,.125,.15,.175,.20]
    fractions.sort()
    power = np.empty((len(fractions),len(P)))
    for group in np.array_split(np.arange(len(P)),32):
        null = signs@parts[:,group]
        crit = np.quantile(null,.99,axis=0,method="higher")
        ratios.extend((crit-np.quantile(null,.1,axis=0,method='lower'))/root[group])
        for i,f in enumerate(fractions):
            power[i,group] = np.mean(null+f*root[group]>crit+1e-10,axis=0)
    print("strict/hot",strict,hot,"N, visits",len(t),len(starts),"best score, grid p",score[best],p)
    print("f90 p10/median/p90",np.percentile(ratios,[10,50,90]))
    print("f, recovery",list(zip(fractions,power.mean(1).round(5))))
    print("model formal S/N min,med,max",np.percentile(f_model*root,[0,50,100]))
    print("formal independent Gaussian f90",np.median((2.32635+1.28155)/root))
    return periods, score.reshape(len(periods),-1).max(1), np.quantile(mx,.95), fractions, power.mean(1), f_model


main, clean, hot = test(), test(True), test(False, True)

fig, (ax,bx) = plt.subplots(1,2,figsize=(11.2,4.8))
fig.subplots_adjust(left=.07,right=.97,bottom=.21,top=.76,wspace=.26)
blue,red,grey = "#15578b","#b04222","#4c6171"
fig.text(.07,.91,"ELG-53   /   Could Gaia detect a hidden K dwarf in the giant’s spectrum?",
         weight="bold",fontsize=14)
fig.text(.07,.835,"TIC 367881745    •    33 Gaia DR4 spectra    /    12 visit groups    /    4,608 trial orbits",color=grey,fontsize=10)
ax.semilogx(main[0],main[1],color=blue,lw=1.5)
ax.axhline(main[2],ls="--",color=red)
ax.text(5.3,main[2]+.07,"95th percentile of noise maxima",color=red,fontsize=9)
ax.set(xlim=(5,100),ylim=(0,max(main[2]+.45,2.9)),xlabel="Trial WD + K period (days)",
       ylabel="Best normalized score at each period")
ax.set_xticks([5,10,20,40,60,100],["5","10","20","40","60","100"])
ax.set_title("A    Search with unknown orbit",loc="left",fontsize=11)
bx.set_title("B    Injection test with orbit supplied",loc="left",fontsize=11)
for result,color,style,label in [(main,blue,"-","5,000 K, all 33"),(clean,grey,"--","5,000 K, 22 non-deblended"),
                                 (hot,"#248775",":","5,250 K, all 33")]:
    bx.plot(np.array(result[3])*100,result[4]*100,color=color,ls=style,lw=2,label=label)
x=main[5]*100
y=100*main[4][main[3].index(main[5])]
bx.scatter(x,y,color=red,zorder=5)
bx.annotate(f"{x:.2f}% light\n{y:.1f}% recovered",(x,y),(.75,63),color=red,
            arrowprops=dict(arrowstyle="-",color=red),fontsize=9)
bx.set(xlim=(0,20),ylim=(0,102),xlabel="Injected K-dwarf continuum in RVS (%)",ylabel="Recovered signals (%)")
bx.legend(loc="lower right",fontsize=8,frameon=False)
for a in (ax,bx):
    a.set_axisbelow(True)
    a.grid(axis="y",alpha=.22)
    a.spines[["top","right"]].set_visible(False)
fig.text(.07,.047,"Panel A scans all orbits for each noise trial. Panel B uses a 1% false-alarm threshold per known orbit and averages over orbits.",
         color=grey,fontsize=9)
fig.savefig(out/"recovery.png",dpi=110)
