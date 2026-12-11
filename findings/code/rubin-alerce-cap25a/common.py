import numpy as np, erfa
EPS=np.radians(23.4392911)
K=0.01720209895  # AU^1.5/day
def earth_bary(mjd_utc):
    """Earth barycentric pos (AU) & vel (AU/d), equatorial ICRS-ish. mjd UTC (approx TT=UTC+69s)."""
    mjd=np.atleast_1d(np.asarray(mjd_utc,float))
    pvh,pvb=erfa.epv00(2400000.5, mjd+69.184/86400.)
    return pvb['p'],pvb['v'],pvh['p']
def unit(ra,dec):
    ra=np.radians(ra);dec=np.radians(dec)
    return np.stack([np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)],-1)
def eq2ecl(v):
    c,s=np.cos(EPS),np.sin(EPS)
    x,y,z=v[...,0],v[...,1],v[...,2]
    return np.stack([x,c*y+s*z,-s*y+c*z],-1)
def ecl2eq(v):
    c,s=np.cos(EPS),np.sin(EPS)
    x,y,z=v[...,0],v[...,1],v[...,2]
    return np.stack([x,c*y-s*z,s*y+c*z],-1)
