import json, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel
from astropy.utils import iers
import astropy.units as U
 
iers.conf.auto_download=False
mu=0.0002959122082855911 # AU^3/day^2
c=173.144632674240 # AU/day
site=EarthLocation.from_geodetic(-70.8065*U.deg,-30.169*U.deg,2200*U.m)
def vec(rad):
    a,d=rad.T
    return np.array([np.cos(d)*np.cos(a),np.cos(d)*np.sin(a),np.sin(d)]).T
def rhs(t,y):
    r=y[:3];return np.r_[y[3:],-mu*r/np.linalg.norm(r)**3]
def model(ts,obs,p):
    span=[min(ts)-.25,max(ts)+.05]
    # Initial state is defined at the integration start.
    sol=solve_ivp(rhs,span,p,rtol=4e-11,atol=1e-12,dense_output=True)
    r=sol.sol(ts)[:3].T - obs
    for _ in range(3):
        ret=ts-np.linalg.norm(r,axis=1)/c
        r=sol.sol(ret)[:3].T-obs
    return r/np.linalg.norm(r,axis=1)[:,None]
def solve(rows):
    arr=np.array([[float(z[k]) for k in ['midpoint_mjd_utc','ra_obs','dec_obs']] for z in rows])
    arr=arr[np.argsort(arr[:,0])]
    t=Time(arr[:,0],format='mjd',scale='utc')
    ts=(t.tdb-t[0].tdb).to_value('day')
    xyz=vec(np.deg2rad(arr[:,1:]))
    er,ev=get_body_barycentric_posvel('earth',t); su,sv=get_body_barycentric_posvel('sun',t)
    st,stv=site.get_gcrs_posvel(t)
    loc=((er-su).xyz.to_value(U.au)+st.xyz.to_value(U.au)).T
    vel=((ev-sv).xyz.to_value(U.au/U.day)+stv.xyz.to_value(U.au/U.day)).T
    spoke=(xyz[-1]-xyz[0])/(ts[-1]-ts[0])
    normal=xyz.mean(axis=0); e=np.cross([0,0,1],normal);e/=np.linalg.norm(e);n=np.cross(normal,e)
    basis=np.stack([e,n],axis=1)
    def f(p):return (((model(ts,loc,p)-xyz)@basis)*206264.806247).ravel()
    sols=[]
    for rho in [1.2,2.,3.0]:
        for rho_dot in [-.004,0,.004]:
            va=vel[0]+rho*spoke+rho_dot*xyz[0]
            ra=loc[0]+rho*xyz[0]-(.25+rho/c)*va
            sol=least_squares(f,np.r_[ra,va],x_scale=[1,1,1,.01,.01,.01],max_nfev=130,diff_step=2e-6)
            err=np.linalg.norm(sol.fun.reshape(-1,2),axis=1); r,v=sol.x[:3],sol.x[3:]
            evec=np.cross(v,np.cross(r,v))/mu-r/np.linalg.norm(r)
            a=1/(2/np.linalg.norm(r)-sum(v*v)/mu)
            ecc=np.linalg.norm(evec)
            if 0.4<a<30 and ecc<1:
                sols.append((float(np.sqrt(np.mean(err*err))),float(max(err)),float(a),float(ecc),sol.x.tolist(),err.tolist()))
    return sorted(sols)[:3]
 

if __name__=='__main__':
    import csv
    from pathlib import Path
    with open(Path(__file__).with_name('astrometry.csv')) as stream:
        rows=list(csv.DictReader(stream))
    candidates=solve(rows)
    for rms,mx,a,e,state,errors in candidates:
        print(f'rms={rms:.3f} arcsec; max={mx:.3f} arcsec; a={a:.5f} AU; e={e:.5f}')
        print(f'residuals (arcsec): {np.round(errors,3).tolist()}')
