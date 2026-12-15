"""ELG-51 epoch audit. Run offline, or --live to rebuild the three derived CSVs.
Live requires albireo at a549a772196e6b94a390a1e38336acdc3aa057d0 and Python 3.12+.
BOSZ 2024, Meszaros et al., A&A 688 A197, CC BY 4.0. Gaia DR4, ESA/DPAC.
"""
import csv
import io
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, lsq_linear, minimize_scalar
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
out = here.parents[1]/"assets"/here.name if here.parent.name == "code" else here
out.mkdir(exist_ok=True, parents=True)
ids = [4932280626718920704, 4932280557999444224]
ref = 2451545 + 17.5*365.25 - 2455197.5
grid = np.arange(-120,121)


def compress(row):
    def arr(k):
        return np.fromstring(row[k].strip("()"),sep=",")
    ok = np.array([x.strip()=="true" for x in row["used_by_agis_al"].strip("()").split(",")])
    if not ok.any():
        return None
    t = np.mean(arr("obs_time_tcb")[ok])/8.64e13-ref
    ang = np.radians(arr("scan_pos_angle")[ok])
    return (t, float(row["obs_time_bary_corr"])/8.64e13, np.sin(ang).mean(),
            np.cos(ang).mean(), float(row["parallax_factor_al"]),
            np.median(arr("centroid_pos_al")[ok]), ok.sum())


def correlate(z, wave, flux):
    c = 299792.458
    g = gaussian_filter1d(flux-1,10/(c*np.diff(np.log(wave)).mean()))
    mask = (z.wave>8480)&(z.wave<8680)
    w = z.wave[mask]
    model = np.array([np.interp(w/(1+u/c),wave,g) for u in grid])
    D = np.vander((w-8580)/100,3)
    for y,err in zip(z.flux[:,mask],z.flux_error[:,mask]):
        ok = np.isfinite(y)&np.isfinite(err)&(err>0)
        if ok.sum()<100:
            yield np.zeros_like(grid)
            continue
        wt = 1/err[ok]
        Q = np.linalg.qr(D[ok]*wt[:,None])[0]
        temp = model[:,ok]*wt
        temp -= (temp@Q)@Q.T
        yield temp@(y[ok]*wt)/np.linalg.norm(temp,axis=1)


def rebuild():
    from albireo import gaia_dr4 as ga
    from albireo.grids import air_to_vacuum
    from albireo.library import _bosz_wave_url, _bosz_url, _BOSZ_FIXED, _read_bosz_shard

    def rows(key, targets):
        payload = ga._datalink_request(targets,key,timeout=1200)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for path in archive.namelist():
                if path.endswith(".csv"):
                    yield from csv.DictReader(io.StringIO(archive.read(path).decode("utf-8-sig")))

    scans = sorted(x for x in map(compress,rows("EPOCH_ASTROMETRY",ids[:1])) if x)
    np.savetxt(here/"scans.csv",scans,fmt="%.12g",delimiter=",",comments="",
               header="t_tcb,bary_days,sin_theta,cos_theta,parallax_factor,al_mas,n")
    rv = sorted((ids.index(int(r["source_id"])),float(r["obs_time_rv"])-ref,
                 float(r["radial_velocity"]),float(r["radial_velocity_error"]),int(r["outlier_status"]))
                for r in rows("EPOCH_PARAMETERS_RVS_SINGLE",ids) if r["rv_validity_flag"]=="true")
    np.savetxt(here/"rv.csv",rv,fmt="%.12g",delimiter=",",comments="",
               header="star,t_bary,rv_kms,sigma_kms,outlier_status")
    spectra = ga.read_epoch_spectra(ga._datalink_request(ids,ga.EPOCH_SPECTRUM,timeout=1200))
    lines = []
    with TemporaryDirectory() as tmp:
        def get(url):
            p = Path(tmp)/url.split("/")[-1]
            urlretrieve(url,p)
            return p
        w = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (w>8440)&(w<8720)
        v = np.asarray(air_to_vacuum(w[keep]))
        for j,teff in enumerate([5500,4250]):
            z = spectra[ids[j]]
            model = get(_bosz_url(teff,4.5,-.25,**_BOSZ_FIXED))
            flux,_ = _read_bosz_shard(model,keep)
            for k,score in enumerate(correlate(z,v,flux)):
                lines.append([j,z.obs_time_rv[k]-ref,z.deblended_ccds[k],*score])
    np.savetxt(here/"ccf.csv",lines,delimiter=",",fmt="%.8g",comments="",
               header="star,t_bary,deblended_ccds,"+",".join(f"v{x}" for x in grid))


if "--live" in sys.argv:
    rebuild()


def load(name):
    return np.loadtxt(here/(name+".csv"),delimiter=",",skiprows=1)


t,dt,s,c,p,y,n = load("scans").T
base = np.c_[s,c,s*t/365.25,c*t/365.25,p]
# Separable two-Kepler fit. Nonlinear P,e,T seeded near the two Gaia periods.
seed = [70.53,.025,14.,615.,.23,258.]
bounds = ([65,0,-100,550,0,-100],[75,.8,100,700,.8,500])


def ellipse(t,par):
    P,e,T = par
    M = (t-T)*2*np.pi/P
    E = M.copy()
    for _ in range(8):
        E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E)


def design(v):
    cols = [base]
    for par in v.reshape(2,3):
        X,Y = ellipse(t+dt,par)
        cols.append(np.c_[c*X,s*X,c*Y,s*Y])
    return np.column_stack(cols)


def elements(coeff):
    A,B,F,G = coeff
    u,l = np.hypot(A+G,B-F),np.hypot(A-G,B+F)
    inc = np.arccos((u-l)/(u+l))
    O = (.5*(np.arctan2(B-F,A+G)+np.arctan2(B+F,A-G)))%np.pi
    w = np.arctan2(-F*np.cos(O)-G*np.sin(O),A*np.cos(O)+B*np.sin(O))
    return inc,O,w


def pole(i,O):
    # North, east, receding. The sign convention gives positive RV on ascending.
    return np.array([np.sin(i)*np.sin(O),-np.sin(i)*np.cos(O),np.cos(i)])


def mutual(a,b):
    return np.degrees(np.arccos(np.clip(a@b,-1,1)))


def solve(index):
    def ls(v):
        D = design(v)[index]
        b = np.linalg.lstsq(D,y[index],rcond=None)[0]
        return b,y[index]-D@b
    v = least_squares(lambda v:ls(v)[1],seed,bounds=bounds).x
    b,res = ls(v)
    el = [elements(u) for u in np.split(b[5:],2)]
    return v,b,el,res


v,b,el,res = solve(np.arange(len(t)))
print("AL transits, CCDs, rms mas",len(t),n.sum(),np.std(res))
print("P,e,T x 2",v,"position, PM, parallax",b[:5])
print("i, folded node, omega",np.degrees(el))
normals = [pole(i,O+np.pi) for i,O,w in el]
print("same / opposite flips",mutual(*normals),mutual(normals[0],pole(*el[1][:2])))


def factors(time,v,el):
    q = []
    for par,(_,_,w) in zip(v.reshape(2,3),el):
        X,Y = ellipse(time,par)
        q.append(np.cos(np.arctan2(Y,X)+w)+par[1]*np.cos(w))
    return np.column_stack([np.ones(len(time)),*q])


rv,ccf = load("rv"),load("ccf")
A = rv[(rv[:,0]==0)&(rv[:,4]==0)]
B = rv[(rv[:,0]==1)&(rv[:,4]==0)]
T,V,U = A[:,1:4].T
D = factors(T,v,el)
fit = np.linalg.lstsq(D/U[:,None],V/U,rcond=None)[0]
print("A N, gamma, signed K",len(T),fit)
weights = B[:,3]**-2
print("B N, mean, formal se",len(B),np.average(B[:,2],weights=weights),weights.sum()**-.5)
for a in [-1,1]:
    for h in [-1,1]:
        model = D*[1,a,h]/U[:,None]
        sol = lsq_linear(model,V/U,bounds=([-np.inf,0,0],np.inf))
        print("folded signs, chi2, gamma/K",a,h,2*sol.cost,sol.x)


def peak(row):
    j = row.argmax()
    assert 0<j<len(grid)-1
    l,m,r = row[j-1:j+2]
    return grid[j]+.5*(l-r)/(l+r-2*m)


for strict in [False,True]:
    use = ccf[ccf[:,2]==0] if strict else ccf
    aa,bb = use[use[:,0]==0],use[use[:,0]==1,3:]
    vc = np.array([peak(r) for r in aa[:,3:]])
    f = np.linalg.lstsq(factors(aa[:,1],v,el),vc,rcond=None)[0]
    total = bb.sum(0)
    jk = np.array([peak(total-r) for r in bb])
    print("pixel fits A,B N, gamma/K, B peak and jackknife SE",len(aa),len(bb),f,
          peak(total),np.std(jk)*np.sqrt(len(bb)-1))

# Leave one group out, same astrometric geometry for the held-in RV fit.
# Groups refer to AL only. All 48 velocities retained in each trial.
trial = []
for block in np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>4)+1):
    a0,b0,el0,_ = solve(np.delete(np.arange(len(t)),block))
    coef = np.linalg.lstsq(factors(T,a0,el0)/U[:,None],V/U,rcond=None)[0]
    trial.append([a0[0],a0[3],mutual(*[pole(i,o) for i,o,w in el0]),*coef])
print("AL deletion tests N, ranges P1 P2 i_mut gamma K1 K2",len(trial),np.percentile(trial,[0,100],axis=0))

# Wide geometry. Rotate both local bases into A's north, east, receding frame.
# Freeze the mean distance and vary B minus A distance z and radial velocity w.
G, mass, pc = 887.128, 2.433, 206264.806
piA,piB = 6.1312867123887+.05986886586628,6.14179680727838+.06208303195257
dist = .5*(1000/piA+1000/piB)
za = 1000/piB-1000/piA
sigz = np.hypot(1000*.0067200772/piA**2,1000*.0092719905/piB**2)
gamma = -.82222223
delta = -.7135999-gamma
sigr = np.hypot(.94029933,.21953914)
muA,muB = np.array([37.990497017,51.543574548]),np.array([37.858903514,50.904712538])


def frame(ra,dec):
    a,h = np.radians([ra,dec])
    return np.array([[-np.sin(h)*np.cos(a),-np.sin(h)*np.sin(a),np.cos(h)],
                     [-np.sin(a),np.cos(a),0],[np.cos(h)*np.cos(a),np.cos(h)*np.sin(a),np.sin(h)]])


R = frame(18.88332995566,-47.56514767932)@frame(18.87850308819,-47.57264601721).T
radial = R[:,2]
los = np.array([0.,0.,1.])


def state(z):
    da,db = dist-z/2,dist+z/2
    pos = (db*radial-da*los)*pc
    speed = 4.74047e-3*(db*(R[:,:2]@muB)-da*np.r_[muA,0])+gamma*(radial-los)
    return pos,speed,np.sqrt(2*G*mass/np.linalg.norm(pos))


def limits(z):
    r,u,esc = state(z)
    mid = -u@radial
    sq = esc**2-u@u+mid**2
    width = np.sqrt(sq) if sq>=0 else np.nan
    return mid-width,mid+width


print("distance, z, sigma_z, delta RV, sigma",dist,za,sigz,delta,sigr)
print("DR3/4 mismatch ratio",abs(5.653297099267646-6.19370856641503)/abs(piA-piB))
for depth in [0.,za]:
    r,u,esc = state(depth)
    print("z, r, v, vesc, RV bounds",depth,np.linalg.norm(r),np.linalg.norm(u+delta*radial),esc,limits(depth))


def force_plane(h):
    r0 = state(0.)[0]
    z = -(h@r0)/(h@(state(1.)[0]-r0))
    r,u,esc = state(z)
    w = -(h@u)/(h@radial)
    return z,w,np.linalg.norm(u+w*radial),esc


# For fixed depth angular momentum = a + w b. The extrema of its normalized
# dot product with the pole occur at RV endpoints or a single stationary point.
def tilt(z,h):
    left,right = limits(z)
    if not np.isfinite(left):
        return 90.
    r,u,_ = state(z)
    a,k = np.cross(r,u),np.cross(r,radial)
    denom = (h@a)*(k@k)-(h@k)*(a@k)
    test = [left,right]
    if denom:
        test.append(np.clip(((h@k)*(a@a)-(h@a)*(a@k))/denom,left,right))
    return min(np.degrees(np.arccos(np.clip(abs(h@(a+w*k))/np.linalg.norm(a+w*k),0,1))) for w in test)


from scipy.optimize import brentq
zlo = brentq(lambda z: state(z)[2]-np.linalg.norm(np.cross(state(z)[1],radial)),-.25,0.)
zhi = brentq(lambda z: state(z)[2]-np.linalg.norm(np.cross(state(z)[1],radial)),0.,.25)
print("zero energy depth endpoints",zlo,zhi)
poles = [pole(*np.radians(x)) for x in [(73.7789065,351.018524),(75.083296,348.671021)]]
for h in poles+normals:
    zz = np.linspace(zlo+1e-9,zhi-1e-9,401)
    j = np.argmin([tilt(z,h) for z in zz])
    opt = minimize_scalar(lambda z:tilt(z,h),bounds=(zz[max(j-1,0)],zz[min(j+1,400)]),method="bounded")
    print("coplanar z, dRV, speed, esc",force_plane(h),"minimum plane angle",opt.fun)

# RV-only local nonlinear fit (no astrometric phase constraint).
def rv_only(params):
    theta = params[:6]
    elrv = [(0,0,x) for x in params[6:]]
    W = factors(T,theta,elrv)/U[:,None]
    coeff = np.linalg.lstsq(W,V/U,rcond=None)[0]
    return W@coeff - V/U, coeff


guess = np.r_[v,[par[2]+np.pi for par in el]]
sol = least_squares(lambda x:rv_only(x)[0],guess,bounds=(bounds[0]+[-10,-10],bounds[1]+[10,10]))
print("RV only",sol.x,rv_only(sol.x)[1],2*sol.cost)

# Check the full allowed depth range from r^2 * v_min^4 = (2GM)^2.
from numpy.polynomial import Polynomial as Poly
r0,u0,_ = state(0.)
r1,u1,_ = state(1.)
def norm2(a,b):
    d = b-a
    return Poly([a@a,2*a@d,d@d])
eq = norm2(r0,r1)*norm2(np.cross(u0,radial),np.cross(u1,radial))**2-(2*G*mass)**2
roots = eq.roots()
assert np.allclose(sorted(roots[np.abs(roots.imag)<1e-7].real),[zlo,zhi])

blue,red,grey = "#115d8c","#b33e25","#435666"
fig = plt.figure(figsize=(11.6,5.8))
gs = fig.add_gridspec(2,2,left=.075,right=.975,bottom=.17,top=.80,hspace=.52,wspace=.26)
fig.text(.074,.92,"ELG-51    /    The two inner orbits agree. Can the fourth star share their plane?",
         weight="bold",fontsize=14)
fig.text(.074,.858,"WDS 01155−4734     •     Gaia DR4     /     106 along-scan transits     /     48 selected velocities of A",color=grey)
for k in range(2):
    ax = fig.add_subplot(gs[k,0])
    P,e,T0 = v[3*k:3*k+3]
    ph = np.linspace(0,1,500)
    model = factors(ph*P+T0,v,el)[:,1+k]*fit[1+k]
    obs = V-fit[0]-D[:,2-k]*fit[2-k]
    ax.plot(ph,model,c=blue,lw=2)
    ax.plot(ph,-model,c=red,ls="--",lw=1.3)
    ax.errorbar(((T-T0)/P)%1,obs,U,fmt="o",ms=3,color=grey,ecolor="#92a4b0",lw=.7)
    ax.set(xlim=(0,1),ylabel="RV (km/s)")
    ax.set_title(f"{P:.2f} days    /    other orbit and systemic motion removed",loc="left",fontsize=10)
    ax.spines[["top","right"]].set_visible(False)
    if k:ax.set_xlabel("Phase from fitted periastron")
ax = fig.add_subplot(gs[:,1])
zz = np.linspace(zlo+1e-8,zhi-1e-8,500)
l,r = np.array([limits(z) for z in zz]).T
ax.fill_between(zz,l,r,color="#b9deda",edgecolor="#187366")
ax.text(.004,.01,"Bound",ha="center",va="center",color="#115342",weight="bold")
for i,h in enumerate(poles):
    z,w,_,_ = force_plane(h)
    ax.scatter(z,w,color=red,marker="x",s=50,lw=2)
    ax.text(z+.006,w-.03,["70.5 d plane","615 d plane"][i],color=red,va="center",fontsize=9)
ax.axhline(delta,color=grey,ls=":",lw=1.2)
ax.text(-.095,1.13,"Catalog ΔRV = +0.109 ± 0.966 km/s",color=grey,fontsize=9)
ax.set(xlim=(-.10,.105),ylim=(-2.22,1.4),xlabel="Distance difference B − A (pc)",ylabel="Radial velocity B − systemic A (km/s)")
ax.set_title("Wide orbit    /    required geometry at 2.433 solar masses",loc="left",fontsize=10)
ax.spines[["top","right"]].set_visible(False)
fig.text(.075,.028,"Blue curves flip both nodes. Dashed curves reverse one sign at fixed amplitude. Red crosses require exact alignment with the indicated plane.",fontsize=9,color=grey)
fig.savefig(out/"nodes.png",dpi=104)
