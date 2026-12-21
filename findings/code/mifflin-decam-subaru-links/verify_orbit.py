"""Replay on a Linux host with a C compiler and the DE440s kernel. See README.txt."""
import sys, json, csv, hashlib, ctypes, math, datetime
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.utils import iers
from jplephem.spk import SPK
import erfa
iers.conf.auto_download=False
if len(sys.argv)!=3 or sys.argv[2] not in ('86a','OH-9682','H501461'):
    raise SystemExit('python3 verify_orbit.py de440s.bsp 86a|OH-9682|H501461')
ROOT=Path(__file__).resolve().parent/sys.argv[2]
K=Path(sys.argv[1])
if hashlib.sha256(K.read_bytes()).hexdigest()!='c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2':
    raise ValueError("Provide the DE440s file listed in README.txt")
eph=SPK.open(str(K))
AU=149597870.7
C=173.14463267424
AS=206264.8062471
GM=np.array([132712440041.2794,22031.86855,324858.592,403503.235625,42828.375816,126712764.1,37940584.84,5794556.4,6836527.1,975.5])*86400**2/AU**3
def jpl(b,t,v=False):
    if v:
        return np.concatenate([q.T for q in eph[0,b].compute_and_differentiate(2400000.5,t)],axis=-1)/AU
    return eph[0,b].compute(2400000.5,t).T/AU
def norm(x): return np.linalg.norm(x,axis=-1)
def unit(x): return x/norm(x)[...,None]
def rms(r): return np.sqrt(np.mean(norm(r)**2))
t0=np.arange(43000.,63000.)
bodies=np.ascontiguousarray(np.stack([jpl(i,t0) for i in [10,*range(1,10)]],axis=1))
lib=ctypes.CDLL(str(ROOT.parent/'gravity.so'))
ptr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
lib.advance.argtypes=[ptr,ptr,ptr,ptr,ptr,ctypes.c_int,ctypes.c_double]
lib.advance.restype=None
config=json.loads((ROOT/'orbit.json').read_text())
data=list(csv.DictReader((ROOT/'positions.csv').open()))
mjd=np.array([float(r['mjd_utc']) for r in data])
utc=Time(mjd,scale='utc',format='mjd')
times=utc.tdb.mjd
dt=np.floor(mjd).astype(int)
lon,x,y=np.array([config['stations'][r['stn']] for r in data]).T
p=jpl(3,times)+eph[3,399].compute(2400000.5,times).T/AU
terrestrial=np.column_stack([x*np.cos(np.radians(lon)),x*np.sin(np.radians(lon)),y])*6378.137/AU
rot=erfa.c2t06a(utc.tt.jd1,utc.tt.jd2,utc.ut1.jd1,utc.ut1.jd2,0.,0.)
p+=np.einsum('nji,nj->ni',rot,terrestrial)
a,d=np.radians(np.array([[float(r['ra_deg']),float(r['dec_deg'])] for r in data])).T
directions=np.stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)],-1)
east=unit(np.cross([0.,0.,1.],directions))
basis=np.stack([east,np.cross(directions,east)],-2)
epoch=config['epoch_mjd_tdb']
trial=np.asarray(config['state_barycentric_icrf_au_au_per_day'])
def residuals(state,step=3.):
    n=len(times)
    out=np.tile(state,(n,1)).astype(float)
    lib.advance(bodies,GM,np.full(n,float(epoch)),np.ascontiguousarray(times),out,n,step)
    dr=out[:,:3]-p
    acc=jpl(10,times)-out[:,:3]
    acc*=GM[0]/norm(acc)[:,None]**3
    lt=norm(dr)/C
    for _ in range(3):
        delta=dr-out[:,3:]*lt[:,None]+.5*acc*lt[:,None]**2
        lt=norm(delta)/C
    return AS*np.einsum('...ij,...j->...i',basis,unit(delta)-directions)
def refit(mask):
    def f(s):return residuals(s)[mask].ravel()
    def jac(s):
        steps=np.array([1e-6]*3+[5e-10]*3)
        return np.array([(f(s+w)-f(s-w))/(2*h) for w,h in zip(np.diag(steps),steps)]).T
    sol=least_squares(f,trial,jac=jac,x_scale='jac',max_nfev=48,ftol=1e-11,xtol=2e-13)
    if not sol.success:raise ArithmeticError(sol.message)
    return residuals(sol.x)
def show(key,r):
    print(key,len(r),'radial RMS and maximum (arcsec)',round(rms(r),6),round(max(norm(r)),6))
allrows=np.ones(len(times),bool)
mask=np.array([r['group']=='fit' for r in data])
ref=residuals(trial)
show('Stored orbit on fit rows',ref[mask])
print('Change with 1-day integration step (arcsec)',max(norm(ref-residuals(trial,1.))))
if np.any(~mask):
    test=refit(mask)
    show('Held outside original fit',test[~mask])
    show('Joint refit',refit(allrows))
else:
    show('Refit',refit(mask))
    print('Number of UTC nights and span (days)',len(set(dt)),round(np.ptp(mjd),5))
    for night in sorted(set(dt)):
        out=dt==night
        show('Omit '+str(datetime.date(1858,11,17)+datetime.timedelta(days=int(night))),refit(~out)[out])
        ix=[i for i in np.argsort(mjd) if out[i] and data[i]['archive_exposure']]
        if len(ix)>=2:
            j,k=ix[0],ix[-1]
            shift=AS*(basis[j]@(directions[k]-directions[j]))
            print('Elapsed minutes, observed and fitted displacement (arcsec)',round((mjd[k]-mjd[j])*1440,4),round(norm(shift),5),round(norm(shift+ref[k]-ref[j]),5))
    ob=np.radians(23.43929111111)
    rot=np.array([[1.,0.,0.],[0.,np.cos(ob),-np.sin(ob)],[0.,np.sin(ob),np.cos(ob)]])
    r,v=(trial-jpl(10,epoch,True)).reshape((2,3))@rot
    h=np.cross(r,v)
    ecc=np.cross(v,h)/GM[0]-unit(r)
    node=np.cross([0.,0.,1.],h)
    A=1/(2/norm(r)-v@v/GM[0])
    E=np.arctan2((v@r)/np.sqrt(A*GM[0]),1-norm(r)/A)
    print('Heliocentric ecliptic J2000 elements',dict(a=float(A),e=float(norm(ecc)),i=float(np.degrees(np.arccos(unit(h)[2]))),node=float(np.degrees(np.arctan2(node[1],node[0]))%360),peri=float(np.degrees(np.arctan2(np.cross(node,ecc)@unit(h),node@ecc))%360),M0=float(np.degrees(E-norm(ecc)*np.sin(E))%360),n=float(np.degrees(np.sqrt(GM[0]/A**3))),epoch=epoch+2400000.5))
if abs(rms(ref[mask])-config['expected_rms_arcsec'])>0.001:raise ValueError("Check the input table, station codes and epoch")

