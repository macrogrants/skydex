"""Necessary conditions for a slow stellar encounter at any time and any stellar RV.

All positions in pc and speeds in km/s. See METHODS.md for the proof.
A nonpositive margin is inconclusive. No orbit solving or RV grid here.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord, Galactocentric, CartesianDifferential
from scipy.special import gamma, gammainc, gammaincc

D, U = 15., 5.
R0, V0 = 8178., 232.
# Dimensionless parameters from galpy 1.12.2. The potential zero point cancels.
RB, BD = .2375, .029994597188218296
AD, A, B = .7574802019371595, .375, .035
NH, Q = 4.852230533527998, .9
MB = 2*np.pi*BD*RB**1.2*gamma(.6)
BASE = Path(__file__).resolve().parent

def frame(r0=R0, vc=V0):
    return Galactocentric(galcen_distance=np.hypot(r0,20.8)*u.pc, z_sun=20.8*u.pc,
        galcen_v_sun=CartesianDifferential([11.1,vc+12.24,7.25]*u.km/u.s))

def phase(ra, dec, plx, east, north, rv, gc):
    c = SkyCoord(ra=np.asarray(ra)*u.deg, dec=np.asarray(dec)*u.deg,
                 distance=(1000/np.asarray(plx))*u.pc,
                 pm_ra_cosdec=np.asarray(east)*u.mas/u.yr,
                 pm_dec=np.asarray(north)*u.mas/u.yr, radial_velocity=np.asarray(rv)*u.km/u.s)
    f = c.transform_to(gc)
    return f.cartesian.xyz.to_value(u.pc).T, f.velocity.d_xyz.to_value(u.km/u.s).T

def dot(a,b):
    return np.einsum('ij,ij->i',a,b)

def lz(x,v):
    return x[:,0]*v[:,1]-x[:,1]*v[:,0]

def radius(x):
    return np.hypot(x[:,0],x[:,1])

def phi(key,R,z,ro=R0,vo=V0):
    R,z = R/ro,z/ro
    if key=='log':
        return vo**2*.5*1.0016*np.log(R*R+(z/Q)**2+.04**2)
    if key!='mw':
        raise ValueError(key)
    r = np.hypot(R,z)
    f = (r/RB)**2
    bulge = -MB*gammainc(.6,f)/r-2*np.pi*BD*RB**.2*gamma(.1)*gammaincc(.1,f)
    disk = -AD/np.hypot(R,A+np.hypot(B,z))
    halo = -NH*np.log1p(r/2.)/r
    return vo**2*(bulge+disk+halo)

def force_ceiling(key,R,ro=R0,vo=V0):
    r = R/ro
    if key=='log':
        return vo**2/ro*1.0016/(Q*r)
    halo = NH*(np.log1p(r/2)-r/(r+2))/r**2
    return vo**2/ro*(MB/r**2+AD/(r*r+(A+B)**2)+halo)

def walls(phi0, observed_R, E, L):
    """Find forbidden cylinders bracketing the continuous cluster orbit."""
    def f(R):
        return phi0(R)+.5*(L/R)**2-E
    assert np.all(f(observed_R)<1e-6)
    result = []
    for k in [.8,1.25]:
        bad = observed_R.copy()
        for _ in range(100):
            blocked = f(bad)>0
            if blocked.all():
                break
            bad = np.where(blocked,bad,k*bad)
        assert (f(bad)>0).all()
        good = observed_R.copy()
        for _ in range(32):
            mid = (good+bad)/2
            blocked = f(mid)>0
            bad = np.where(blocked,mid,bad)
            good = np.where(blocked,good,mid)
        bad += np.sign(k-1)  # move 1 pc farther out into the forbidden region
        assert (f(bad)>0).all()
        result.append(bad)
    return result

def states(tab,ro=R0,vo=V0):
    gc = frame(ro,vo)
    x,c = phase(tab.cra,tab.cdec,tab.cplx,tab.cpe,tab.cpn,tab.crv,gc)
    args = tab.ra,tab.dec,tab.parallax,tab.pmra,tab.pmdec
    s,w = phase(*args,np.zeros(len(tab)),gc)
    _,wt = phase(*args,np.full(len(tab),100.),gc)
    n = wt-w
    n /= np.linalg.norm(n,axis=1)[:,None]
    return x,c,s,w,n

def limits(key, st, ro=R0, vo=V0, D=D, U=U):
    x,c,s,w,n = st
    def pot(R,z=0):
        return phi(key,R,z,ro,vo)
    E = pot(radius(x),x[:,2])+.5*dot(c,c)
    L = lz(x,c)
    lo,hi = walls(pot,radius(x),E,L)
    assert (lo>D).all() and (hi>lo).all()
    vmax = np.sqrt(2*(E-pot(lo)))
    eta = force_ceiling(key,lo-D,ro,vo)
    cap = U*vmax+.5*U**2+D*eta
    J = U*(hi+D)+D*vmax
    rvmin = -dot(w,n)
    minimum = pot(radius(s),s[:,2])+.5*dot(w,w)-E-.5*rvmin**2
    dL,alpha = lz(s,w)-L,lz(s,n)
    assert np.all(abs(alpha)>1e-8)
    aa,bb = (-J-dL)/alpha,(J-dL)/alpha
    left,right = np.minimum(aa,bb),np.maximum(aa,bb)
    def gap(omega, ceiling):
        # General change of invariant Q=E-omega*Lz, quadratic in the stellar RV.
        def delta(rv):
            return minimum+.5*(rv-rvmin)**2-omega*(dL+alpha*rv)
        least = delta(np.clip(rvmin+omega*alpha,left,right))
        most = np.maximum(delta(left),delta(right))
        return np.maximum(least-ceiling,-most-ceiling)
    simple = gap(0,cap)
    omega = np.sign(L)*np.sqrt(2*(pot(hi)-pot(lo))/(hi**2-lo**2))
    def residual2(R):
        return 2*(E-pot(R))-2*omega*L+(omega*R)**2
    W = np.sqrt(np.maximum(residual2(lo),residual2(hi)))
    capQ = U*W+.5*U**2+D*(eta+np.abs(omega)*(vmax+U))
    combined = np.maximum(simple,gap(omega,capQ))
    assert np.isfinite(combined).all()
    return pd.DataFrame(dict(inner_pc=lo,outer_pc=hi,vmax=vmax,grad=eta,
        E_limit=cap,L_limit=J,rv_E=rvmin,min_delta_E=minimum,rv_L_low=left,
        rv_L_high=right,E_margin=minimum-cap,EL_margin=simple,omega=omega,
        W=W,Q_limit=capQ,margin=combined))

def test(tab,ro=R0,vo=V0):
    st = states(tab,ro,vo)
    y = tab[['row','source_id','host','label']].reset_index(drop=True).copy()
    for key in ['mw','log']:
        y = y.join(limits(key,st,ro,vo).add_prefix(key+'_'))
    for name,k in [('energy','E_margin'),('separate','EL_margin'),('joint','margin')]:
        y[name] = (y['mw_'+k]>1e-5)&(y['log_'+k]>1e-5)
    return y

def load():
    return pd.read_csv(BASE/'inputs.csv',float_precision='round_trip')

if __name__=='__main__':
    import sys
    out = test(load())
    out.to_csv(sys.argv[1] if len(sys.argv)>1 else 'reconstructed.csv',index=False,float_format='%.10g')
    for key in ['energy','separate','joint']:
        print(key,int(out[key].sum()),'label 2',int(out.loc[out.label==2,key].sum()))
    print(out[out.source_id==4426435871273922560].T.to_string())
