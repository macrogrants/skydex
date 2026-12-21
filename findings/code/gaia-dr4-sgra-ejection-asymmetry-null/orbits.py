"""Shared orbit helpers for Skydex HVS hunts (galactic-centre-cluster-hvs). Astropy Galactocentric (R0=8.122, v_sun=12.9,245.6,7.78) -> galpy."""
import numpy as np, astropy.units as u
from galpy.orbit import Orbit
RO,VO=8.21,233.1   # McMillan17 units
def to_galpy(x,y,z,vx,vy,vz):
    R=np.hypot(x,y); vR=(x*vx+y*vy)/R; vT=-(x*vy-y*vx)/R
    return np.c_[R/RO,vR/VO,vT/VO,z/RO,vz/VO,np.arctan2(y,-x)]
def rmin(vxvv,pot,tmax_myr=100,n=201,sign=-1):
    """closest approach to Sgr A* (kpc) over tmax; sign=-1 backward, +1 forward"""
    ts=np.linspace(0,sign*tmax_myr,n)*u.Myr
    o=Orbit(vxvv,ro=RO,vo=VO); o.integrate(ts,pot,method='dop853_c')
    r=np.sqrt(o.R(ts)**2+o.z(ts)**2)
    return r.min(axis=1), ts[r.argmin(axis=1)].to_value(u.Myr)

def screen_chunk(V):
    from galpy.potential.mwpotentials import McMillan17
    b,tb=rmin(V,McMillan17,sign=-1); fw,tf=rmin(V,McMillan17,sign=+1)
    return b,tb,fw,tf
