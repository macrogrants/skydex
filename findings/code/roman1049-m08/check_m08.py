"""Reproduce the one-night M08 check with Python 3.12, numpy, scipy,
astropy, spiceypy and a local JPL de440.bsp. No network requests.
Usage: python check_m08.py /path/to/de440.bsp
The Roman columns are predicted BCRS states at the header epochs.
The four exposure timestamps are start + half effective integration.
The last three rows use TAI alert midpoints converted to UTC.
"""
from pathlib import Path
import csv
import sys
import math

import numpy as np
import spiceypy as sp
from scipy.optimize import least_squares
from astropy.coordinates import EarthLocation
from astropy.time import Time
from astropy import units as u
from astropy.utils import iers

iers.conf.auto_download = False
iers.conf.auto_max_age = None
sp.furnsh(sys.argv[1])
au, c, mu = 149597870.7, 299792.458, 132712440041.94
with Path(__file__).with_name("measurements.csv").open(encoding="utf8", newline="") as f:
    data = list(csv.DictReader(f))
assert [r["observer"] for r in data] == ["Roman"]*4 + ["X05"]*3
T = Time([r["utc"] for r in data], scale="utc")
rd = np.array([[r["ra_deg"], r["dec_deg"]] for r in data], float)
sig = np.array([r["adopted_sigma_as"] for r in data], float)
et = (T.tdb.jd - 2451545)*86400
t = et-et[0]
site = EarthLocation.from_geodetic(-70.74942, -30.24463, 2647)


def earthsite(te):
    times = Time(2451545+te/86400, format="jd", scale="tdb")
    center = sp.spkpos("399", te, "J2000", "NONE", "0")[0]
    return np.asarray(center) + site.get_gcrs_posvel(times)[0].xyz.to_value(u.km).T


positions = []
for i, r in enumerate(data[:4]):
    dt = (T.utc.mjd[i]-float(r["ephem_mjd"]))*86400
    xyz = np.array([float(r[k+"_km"]) for k in "xyz"])
    vel = np.array([float(r["v"+k+"_kms"]) for k in "xyz"])
    positions.append(xyz+dt*vel)
obs = np.vstack((positions, earthsite(et[4:])))
sun = sp.spkgeo(10, float(et[0]), "J2000", 0)[0]
sunp, sunv = sun[:3], sun[3:]
A = 180/math.pi*3600
ra, de = np.radians(rd).T
uv = np.c_[np.cos(de)*np.cos(ra), np.cos(de)*np.sin(ra), np.sin(de)]
east = np.c_[-np.sin(ra), np.cos(ra), ra*0]
north = np.c_[-np.sin(de)*np.cos(ra), -np.sin(de)*np.sin(ra), np.cos(de)]


def state(par, vr):
    """Heliocentric state at emission of the first observed light, km and km/s.
    vr is the projection of the heliocentric velocity onto the initial sightline.
    """
    x, y, distance, ve, vn = par
    u0 = uv[0]+(x*east[0]+y*north[0])/A
    u0 /= np.linalg.norm(u0)
    r = obs[0]+distance*au*u0-(sunp-sunv*distance*au/c)
    v = ve*east[0]+vn*north[0]+vr*uv[0]
    return r, v


def residuals(par, vr):
    # Cubic solar-gravity expansion for this 4.36 h interval only.
    r, v = state(par, vr)
    a = -mu*r/np.linalg.norm(r)**3
    jerk = -mu*(v-3*r*(v@r)/(r@r))/np.linalg.norm(r)**3
    dt = t.copy()
    for _ in range(4):
        dd = dt[:, None]
        delta = r+dd*(v+dd*(a/2+dd*jerk/6))+sunp+(dd-par[2]*au/c)*sunv-obs
        rho = np.linalg.norm(delta, axis=1)
        dt = t+(par[2]*au-rho)/c
    return np.c_[(delta*east).sum(1), (delta*north).sum(1)] * A/rho[:,None]


def fit(vr, keep=slice(None)):
    sol = least_squares(lambda p: (residuals(p,vr)[keep]/sig[keep,None]).ravel(),
                        [0.,0.,2.81,-10.,-11.], x_scale="jac", xtol=1e-12, ftol=1e-11)
    if not sol.success:
        raise ArithmeticError(sol.message)
    r, v = state(sol.x, vr)
    ecc = np.linalg.norm(np.cross(v,np.cross(r,v))/mu-r/np.linalg.norm(r))
    sem = 1/(2/np.linalg.norm(r)-v@v/mu)/au
    return sol.x[2], sem, ecc, 2*sol.cost, residuals(sol.x,vr), np.linalg.norm(r)/au


for tag, use in (("Roman", slice(4)), ("Rubin", slice(4,None))):
    offset = (rd[use]-rd[use][0])*[3600*np.cos(de[use][0]),3600]
    rate, intercept = np.polyfit((t[use]-t[use][0])/3600,offset,1)
    print(tag, "east, north in arcsec/h", rate)
    print(tag, "first to last in arcsec", np.linalg.norm(offset[-1]))
B = positions[0]-earthsite(et[:1])[0]
perp = np.linalg.norm(B-uv[0]*(uv[0]@B))
dist, sem, ecc, chi, residual, r = fit(5)
print("Arc hours", t[-1]/3600, "simultaneous baseline km", np.linalg.norm(B))
print("Projected km", perp, "parallax scale arcsec", perp*A/(dist*au))
print("At +5 km/s: range, a, e, chi2 (9 dof), solar distance", dist, sem, ecc, chi, r)
for j in range(4,7):
    miss = fit(5,np.array([0,1,2,3,j]))[4]
    print("Rubin row kept", j+1, "all three Rubin offsets (mas)",
          np.linalg.norm(miss[4:],axis=1)*1000)
for j in range(7):
    print("Leave out", j+1, "mas", 1000*np.linalg.norm(fit(5,np.arange(7)!=j)[4][j]))
grid = np.array([fit(vr)[:4] for vr in range(-20,21)])
for name, choose in (("Bound",grid[:,1]>0),("e < 0.3",grid[:,2]<.3)):
    print(name, "number and min/max of range, a, e, chi2",
          choose.sum(), grid[choose].min(0), grid[choose].max(0))
