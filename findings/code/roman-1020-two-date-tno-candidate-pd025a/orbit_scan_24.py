"""Two-body, light-time-corrected heliocentric orbit scan for PD-025-A (24 WFI18 positions).
Needs numpy, scipy, astropy. Reads detections_24.csv next to this file; runs from any directory."""
import csv, os
import numpy as np
from astropy.time import Time
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "detections_24.csv"))))
f = lambda k: np.array([float(r[k]) for r in rows])
ra, dec = np.radians(f("ra_deg")), np.radians(f("dec_deg"))
obs = np.c_[f("roman_x_au"), f("roman_y_au"), f("roman_z_au")]      # Roman, heliocentric ICRF (JPL Horizons -211)
mjd = Time([r["mid_UTC"] for r in rows], scale="utc").tdb.mjd
t = mjd - mjd[0]
GM, c, AS, SIG = 2.959122082855911e-4, 173.1446326846693, 206264.806247, 0.03
unit = lambda a, d: np.array([np.cos(a)*np.cos(d), np.sin(a)*np.cos(d), np.sin(d)])
u0 = unit(ra[0], dec[0]); E = np.array([-np.sin(ra[0]), np.cos(ra[0]), 0]); N = np.cross(u0, E)

def model(p, rho, full=False):
    x = obs[0] + rho*unit(ra[0] + p[0]/AS/np.cos(dec[0]), dec[0] + p[1]/AS)
    v = (p[2]*E + p[3]*N + p[4]*u0)*1e-3
    r = np.linalg.norm(x); a = -GM*x/r**3; j = -GM*(v - 3*x*(x@v)/r**2)/r**3
    dt = t[:, None]
    for _ in range(4):
        y = x + dt*(v + dt*(a/2 + dt*j/6)) - obs
        dt = (t - (np.linalg.norm(y, axis=1) - rho)/c)[:, None]
    res = np.c_[(np.arctan2(y[:, 1], y[:, 0]) - ra)*np.cos(dec), np.arctan2(y[:, 2], np.hypot(y[:, 0], y[:, 1])) - dec]*AS
    return (res, r, v@v/2 - GM/r) if full else res.ravel()/SIG

def solve(rho, bound):
    s = least_squares(model, [0, 0, 2., 1., 0], args=(rho,), x_scale=[.01, .01, .1, .1, 1], max_nfev=200)
    p = s.x
    if bound and model(p, rho, True)[2] >= 0:                       # best orbit at the escape-speed limit
        lim = .999999*np.sqrt(2*GM/np.linalg.norm(obs[0] + rho*u0))*1e3
        g = lambda q: np.array([q[0], q[1], lim*np.cos(q[2])*np.cos(q[3]), lim*np.sin(q[2])*np.cos(q[3]), lim*np.sin(q[3])])
        b = np.arccos(min(.999, np.hypot(p[2], p[3])/lim))
        s = min((least_squares(lambda q: model(g(q), rho), [p[0], p[1], np.arctan2(p[3], p[2]), k*b], x_scale=[.01, .01, .01, .1], max_nfev=200) for k in (-1, 1)), key=lambda s: s.cost)
        p = g(s.x)
    res, r, e = model(p, rho, True)
    return r, 2*s.cost, np.sqrt((res**2).mean()), e < 0

for label, bound in (("all orbits", False), ("bound orbits only", True)):
    out = [solve(rho, bound) for rho in np.arange(33, 56.01, .5)]
    m = min(out, key=lambda o: o[1]); ok = [o[0] for o in out if o[1] - m[1] < 4]
    print(f"{label}: best r = {m[0]:.1f} au, chi2 = {m[1]:.1f} for {2*len(t)} values, rms = {m[2]:.4f} arcsec per axis, bound = {m[3]}; delta chi2 < 4 for r = {ok[0]:.1f} to {ok[-1]:.1f} au")
for night in (mjd < mjd[0] + 1, mjd > mjd[0] + 1):
    h = (mjd[night] - mjd[night].mean())*24
    a = np.polyfit(h, (ra[night] - ra[0])*np.cos(dec[0])*AS, 1)[0]; b = np.polyfit(h, (dec[night] - dec[0])*AS, 1)[0]
    print(f"night of MJD {int(mjd[night][0])}: {night.sum()} positions, {np.hypot(a, b):.3f} arcsec/h, PA {np.degrees(np.arctan2(a, b)):.1f} deg")
