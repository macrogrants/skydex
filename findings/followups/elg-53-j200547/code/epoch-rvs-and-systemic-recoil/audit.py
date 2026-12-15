"""ELG-53. Offline by default. --live refreshes spectra and correlation table.
Albireo a549a772196e6b94a390a1e38336acdc3aa057d0, Python 3.12+ for --live.
BOSZ 2024 (Meszaros et al., A&A 688 A197, doi:10.17909/T95G68, CC BY 4.0).
"""
import csv
from pathlib import Path
import sys
import tempfile
from urllib.request import urlretrieve

import numpy as np
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
out = here.parents[1]/"assets"/here.name if here.parent.name == "code" else here
out.mkdir(exist_ok=True, parents=True)
table = here/"profiles.csv"
ids = [4299153377290229248, 4299153381592403712, 4299153381592404352]
vel = np.arange(-200, 201, 2)


def profiles(z, v, f):
    """Quadratic continuum projected out of each spectrum and template."""
    c = 299792.458
    g = gaussian_filter1d(f-1, 11/(c*np.diff(np.log(v)).mean()))
    mask = (z.wave > 8480) & (z.wave < 8680)
    w = z.wave[mask]
    T = np.array([np.interp(w/(1+u/c), v, g) for u in vel])
    X = np.vander((w-8580)/100, 3)
    for y in z.flux[:, mask]:
        ok = np.isfinite(y)
        P = np.linalg.qr(X[ok])[0]
        r = y[ok]-P@(P.T@y[ok])
        tmp = T[:, ok].copy()
        tmp -= (tmp@P)@P.T
        yield (tmp@r)/np.std(r)/np.linalg.norm(tmp, axis=1)


def rebuild():
    from albireo import gaia_dr4 as ga
    from albireo.grids import air_to_vacuum
    from albireo.library import _bosz_url, _bosz_wave_url, _read_bosz_shard, _BOSZ_FIXED
    raw = ga._datalink_request(ids, ga.EPOCH_SPECTRUM, timeout=1200)
    spectra = ga.read_epoch_spectra(raw)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        def get(url):
            path = Path(tmp)/url.split("/")[-1]
            urlretrieve(url, path)
            return path

        wave = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (wave > 8440) & (wave < 8720)
        v = np.asarray(air_to_vacuum(wave[keep]))
        for label, i, teff, gravity, mh in [
            ("A", 0, 4750, 2.5, .25), ("B", 1, 6000, 4.5, 0.),
            ("C", 2, 6000, 4.5, -.5), ("B2", 1, 5500, 4.5, -.5)]:
            z = spectra[ids[i]]
            path = get(_bosz_url(teff, gravity, mh, **_BOSZ_FIXED))
            f, _ = _read_bosz_shard(path, keep)
            for j, score in enumerate(profiles(z, v, f)):
                rows.append([label, z.obs_time_rv[j], int(z.is_contaminated[j]),
                             z.deblended_ccds[j], *np.round(score, 6)])
    with table.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["label", "obs_time_rv", "contaminated", "deblended_ccds",
                         *[f"v{i}" for i in vel]])
        writer.writerows(rows)


if "--live" in sys.argv:
    rebuild()
with table.open() as stream:
    rows = list(csv.reader(stream))[1:]


def select(name, strict=False):
    r = np.array([a[1:] for a in rows if a[0] == name], float)
    use = (r[:, 1] == 0) & ((r[:, 2] == 0) | (not strict))
    return r[use, 0] + 2455197.5-(2451545+17.5*365.25), r[use, 3:]


def phase(t):
    # Gaia DR4 nss_two_body_orbit, fixed astrometric elements, TCB from J2017.5
    M = (t-302.369302)*2*np.pi/1961.600893
    e, om = .2272794648, np.radians(87.006319)
    E = M.copy()
    for _ in range(9):
        E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu = np.arctan2(np.sqrt(1-e*e)*np.sin(E), np.cos(E)-e)
    return np.cos(nu+om)+e*np.cos(om)


def groups(t):
    return np.r_[0, np.flatnonzero(np.diff(t) > 4)+1]


def host(strict):
    t, C = select("A", strict)
    j = C.argmax(1)
    assert np.all((j > 0) & (j < len(vel)-1))
    l, p, r = C[np.arange(len(j))[:, None], j[:, None]+[-1, 0, 1]].T
    rv = vel[j]+(l-r)/(l+r-2*p)
    X = np.column_stack([np.ones(len(t)), phase(t)])
    fit = np.linalg.lstsq(X, rv, rcond=None)[0]
    blocks = np.split(np.arange(len(t)), groups(t)[1:])
    rng = np.random.default_rng(53)
    draws = []
    for sample in rng.integers(len(blocks), size=(5000, len(blocks))):
        ii = np.concatenate([blocks[i] for i in sample])
        if np.ptp(X[ii, 1]) > .2:
            draws.append(np.linalg.lstsq(X[ii], rv[ii], rcond=None)[0])
    print("A, N, groups, max group, gamma/K, bootstrap 16/84", len(t), len(blocks),
          max(map(len, blocks)), fit, np.percentile(draws, [16, 84], axis=0))
    return t, rv, fit


def stack(name, strict):
    t, C = select(name, strict)
    profile = C.sum(0)/np.sqrt(len(C))
    parts = np.add.reduceat(C[:, vel == 40].ravel(), groups(t))
    # One-sided fixed-velocity test under blockwise sign symmetry.
    if len(parts) <= 18:
        b = np.arange(2**len(parts))[:, None]
        signs = 1-2*((b >> np.arange(len(parts))) & 1)
    else:
        signs = np.random.default_rng(53).choice([-1, 1], (49999, len(parts)))
        signs = np.vstack([np.ones(len(parts)), signs])
    p = np.mean(signs@parts >= parts.sum()-1e-9)
    print(name, len(C), "groups", len(parts), "peak", vel[profile.argmax()],
          "score at 40", profile[vel == 40], "sign p", p)
    return profile


# Gaia DR4 gaia_source, order A,B. Independent errors between sources.
pm = np.array([[-4.691886273, -8.298637383], [-4.697677447, -8.305809985]])
errors = [(.01809015, .049203645, -.6195599), (.024123086, .015299017, -.042912412)]
cov = sum(np.array([[x*x, x*y*c], [x*y*c, y*y]]) for x, y, c in errors)
diff = pm[1]-pm[0]
plx = np.array([.3339103514+.0522664731, .3173130532+.0490206410])
ra, dec = np.radians([[301.44551679755, 301.44645151834], [8.91711865229, 8.91888434756]])
sep = 3600*np.degrees(2*np.arcsin(np.sqrt(np.sin((dec[0]-dec[1])/2)**2 +
      np.cos(dec).prod()*np.sin((ra[0]-ra[1])/2)**2)))
s = sep*1000/plx[0]
vt = 4.74047*np.linalg.norm(diff)/plx[0]
G, giant, rem, third = 887.128, 1.25, 2.29, 1.07
m = giant+rem
total = m+third
esc = np.sqrt(2*G*total/s)
print("sep, s, dPM, chi2, parallax sigma, vt, escape, radial allowance", sep, s,
      np.linalg.norm(diff), diff@np.linalg.solve(cov, diff),
      abs(np.diff(plx))/np.hypot(.01152477,.04101291), vt, esc, np.sqrt(esc**2-vt**2))
print("remnant-only, zero mass loss, mapping parent's rounded 90% recoil quantiles",
      np.array([.68, 1.04, 1.57, 2.29])*m/rem)
# Illustrative symmetric instantaneous ejection, no natal impulse or later evolution.
e = .2272794648
a = (m*(1961.600893/365.25)**2)**(1/3)
dm = e*m
r0 = a*(1-e)
u = np.sqrt(G*(m+dm)/r0)
w = dm/m * giant/(m+dm)*u
assert np.isclose(1/(2/r0-u*u/(G*m)), a)
rmax = G*(np.sqrt(total+dm)+np.sqrt(2*total))**2/w**2
print("dm, pre-collapse inner AU, Blaauw recoil, outer radius ceiling", dm, r0, w, rmax)
print("circular outer cutoff at projected radius", w*np.sqrt(rmax/s))

blue, red, grey = "#115a91", "#b44224", "#566778"
fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.6))
fig.subplots_adjust(left=.07, right=.98, bottom=.22, top=.77, wspace=.24)
fig.text(.07,.91,"ELG-53   /   Gaia resolves the giant’s motion but leaves B’s velocity open",
         fontsize=15, weight="bold")
t, rv, fit = host(False)
tc, rc, fc = host(True)
x = np.linspace(-1000,1000,600)
ax.plot(x, fit[0]+fit[1]*phase(x), color=blue, label="Fit to all 33 spectra")
ax.axhline(fit[0], color=grey, ls="--", lw=1)
ax.scatter(t,rv,facecolors="white",edgecolors=red,label="Deblended",zorder=4)
ax.scatter(tc,rc,color=blue,s=21,label="No deblending",zorder=5)
ax.set(xlabel="TCB days from J2017.5", ylabel="Velocity (km/s)", ylim=(16,58))
ax.set_title("A    Giant at the DR4 orbital elements",loc="left",fontsize=11)
ax.legend(frameon=False,fontsize=8,loc="lower center",ncol=3,handlelength=1,columnspacing=1)
for name, strict, label, color, style in [
        ("C",True,"Foreground star (22)",grey,":"),
        ("B",False,"B (22)",red,"--"),("B",True,"B without deblending (16)",blue,"-")]:
    bx.plot(vel,stack(name,strict),style,color=color,label=label,lw=2)
for strict in (False,True):
    stack("B2",strict)
bx.axvline(40,color="black",lw=1,alpha=.6)
bx.set(xlabel="Trial velocity (km/s)",ylabel="Correlation sum / √N",xlim=(-200,200))
bx.set_title("B    Candidate and foreground control",loc="left",fontsize=11)
bx.legend(frameon=False,fontsize=8,loc="upper left")
for p in (ax,bx):
    p.spines[["top","right"]].set_visible(False)
    p.grid(axis="y",alpha=.2)
fig.text(.07,.038,"Dashed horizontal line shows the fitted systemic velocity. Vertical line marks +40 km/s. Scores are not detection significances.",fontsize=9,color=grey)
fig.savefig(out/"spectra.png",dpi=116)
# Independent integration of the parent's bound + apocentre cut.
# x = direction cosine along the original circular velocity. Integrate the
# remaining azimuth analytically via the CDF of sin(phi)^2 for uniform phi.
def retention(radius):
    vc = np.sqrt(G*total/radius)
    x = (np.arange(4096)+.5)/2048-1
    speeds = np.linspace(0, 4, 801)
    rate = []
    for k in speeds:
        E = (k*k-vc*vc)/2 + vc*k*x
        if radius >= s:
            rate.append(np.mean(E < 0))
        elif k == 0:
            rate.append(0.)
        else:
            limit = (2*(E+G*total/s)*(s/radius)**2-(vc+k*x)**2)/(k*k*(1-x*x))
            rate.append(np.mean((E < 0)*2/np.pi*np.arcsin(np.sqrt(np.clip(limit, 0, 1)))))
    cdf = np.cumsum(np.r_[0, np.convolve(rate, [.5,.5], mode="valid")])
    return np.interp(.9, cdf/cdf[-1], speeds)


for radius in [3000, 6000, 12000, 21853]:
    q90 = retention(radius)
    print("radius, systemic q90, remnant q90 (no mass loss)", radius, q90, q90*m/rem)

def catalog():
    """Optional direct checks against the public archives."""
    import io
    from urllib.parse import urlencode
    from urllib.request import urlopen

    def tap(sql):
        data = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=sql))
        with urlopen("https://gea.esac.esa.int/tap-server/tap/sync", data.encode(), timeout=180) as f:
            return list(csv.DictReader(io.StringIO(f.read().decode("utf-8-sig"))))

    where = " WHERE source_id IN (" + ",".join(map(str, ids)) + ")"
    for source, cols in [
            ("gaiadr3.gaia_source", "pmra,pmdec"),
            ("gaiadr4.gaia_source", "ra,dec,parallax,parallax_error,tentative_parallax_bias,"
             "pmra,pmdec,pmra_error,pmdec_error,pmra_pmdec_corr,ruwe"),
            ("gaiadr4.all_source_photometry", "phot_bp_n_contaminated_transits,phot_rp_n_contaminated_transits"),
            ("gaiadr4.all_source_rvs", "rv_nb_transits,radial_velocity_single_is_valid,rv_nb_deblended_transits"),
            ("gaiadr4.nss_two_body_orbit", "period,t_periastron,arg_periastron,eccentricity,inclination"),
            ("gaiadr4.nss_masses", "m1,m2,flag")]:
        print(source, tap(f"SELECT source_id,{cols} FROM {source}"+where))
    field = tap("SELECT source_id,parallax,parallax_error,tentative_parallax_bias,pmra,pmdec "
                "FROM gaiadr4.gaia_source WHERE 1=contains(point(ra,dec),"
                "circle(301.4455168,8.9171187,0.5)) AND phot_g_mean_mag<=17")
    n, matches = 0, []
    for row in field:
        if not row["pmra"] or int(row["source_id"]) in ids[:2]:
            continue
        n += 1
        par = float(row["parallax"])-float(row["tentative_parallax_bias"] or 0)
        if abs(par-plx[0]) <= 2*np.hypot(float(row["parallax_error"]), .01152477):
            matches.append(np.linalg.norm(np.array([float(row[k]) for k in ("pmra","pmdec")])-pm[0]))
    print("field, within 1 mas/yr, closest", n, sum(v <= 1 for v in matches), min(matches))
    url = ("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv"
           "?ra=301.446452&dec=8.918884&radius=0.0004")
    with urlopen(url, timeout=90) as f:
        for r in csv.DictReader(io.StringIO(f.read().decode())):
            print("PS1 grizy", [r[b+"MeanPSFMag"] for b in "grizy"])


if "--catalog" in sys.argv:
    catalog()
