"""Joint orbit fit of the 2003, 2017 and 2026 positions of 2003 UE292.

Barycentric integration with the Sun (inner planets added to its mass) and the four giant planets,
light-time corrected, topocentric for ground stations and Horizons positions for Roman.
Needs numpy, scipy, astropy. Run: python3 fit_orbit.py
"""
import csv, os
import numpy as np
from astropy import units as u
from astropy.coordinates import EarthLocation, get_body_barycentric, get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = "warn"
AU = 149597870.7
C = 173.1446326846693
GM = 0.01720209895**2
MASS = {"jupiter": 1 / 1047.3486, "saturn": 1 / 3497.898, "uranus": 1 / 22902.98, "neptune": 1 / 19412.24}
SITES = {"695": (248.4056, .84947, .52647), "W84": (289.19358, .865572, -.499793), "T14": (204.53109, .941717, .337240)}
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "positions.csv"))))


def bary(body, t):
    return get_body_barycentric(body, t, ephemeris="builtin").xyz.to_value(u.au)


def observer(r):
    t = Time(r["utc"], scale="utc")
    e = bary("earth", t.tdb)
    if r["stn"] == "289":
        return t.tdb.mjd, e + np.array([float(r[k]) for k in ("x_km", "y_km", "z_km")]) / AU
    lon, c, s = SITES[r["stn"]]
    R = 6378.137
    a = np.radians(lon)
    loc = EarthLocation.from_geocentric(R * c * np.cos(a), R * c * np.sin(a), R * s, unit=u.km)
    return t.tdb.mjd, e + loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au)


grid = np.arange(52900, 61400, 20.0)
from scipy.interpolate import CubicSpline
TAB = {b: CubicSpline(grid, bary(b, Time(grid, format="mjd", scale="tdb")).T) for b in ["sun", *MASS]}


def acc(t, y):
    d = TAB["sun"](t) - y[:3]
    a = GM * (1 + 5.98e-6) * d / np.linalg.norm(d)**3
    for b, m in MASS.items():
        d = TAB[b](t) - y[:3]
        a = a + GM * m * d / np.linalg.norm(d)**3
    return np.r_[y[3:], a]


def predict(y0, t0, T, O):
    kw = dict(rtol=1e-10, atol=1e-13, dense_output=True)
    lo = solve_ivp(acc, (t0, T.min() - 2), y0, **kw).sol
    hi = solve_ivp(acc, (t0, T.max() + 1), y0, **kw).sol
    out = []
    for t, o in zip(T, O):
        d = 40.0
        for _ in range(4):
            te = t - d / C
            v = (lo(te) if te < t0 else hi(te))[:3] - o
            d = np.linalg.norm(v)
        out.append((np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2] / d)), d))
    return np.array(out)


def elements(y, t):
    e = np.radians(84381.448 / 3600)
    M = np.array([[1, 0, 0], [0, np.cos(e), np.sin(e)], [0, -np.sin(e), np.cos(e)]])
    s = TAB["sun"]
    x, v = M @ (y[:3] - s(t)), M @ (y[3:] - s(t, 1))
    r = np.linalg.norm(x)
    h = np.cross(x, v)
    ev = np.cross(v, h) / GM - x / r
    ec = np.linalg.norm(ev)
    a = 1 / (2 / r - v @ v / GM)
    node = np.arctan2(h[0], -h[1])
    N = np.array([np.cos(node), np.sin(node), 0])
    w = np.arctan2(np.cross(N, ev) @ h / np.linalg.norm(h), N @ ev)
    E = np.arctan2(x @ v / np.sqrt(GM * a), 1 - r / a)
    d = lambda q: float(np.degrees(q) % 360)
    return dict(a=a, e=ec, i=d(np.arccos(h[2] / np.linalg.norm(h))), node=d(node), peri=d(w), M0=d(E - ec * np.sin(E)), n=float(np.degrees(np.sqrt(GM / a**3))), epoch=t + 2400000.5, r=r)


def fit(sel, label):
    R = [r for r in rows if sel(r)]
    P = [observer(r) for r in R]
    T = np.array([p[0] for p in P])
    O = np.array([p[1] for p in P])
    ra, de, sg = (np.array([float(r[k]) for r in R]) for k in ("ra_deg", "dec_deg", "sigma_arcsec"))
    k = -1
    t0, o0 = T[k], O[k]
    a0, d0 = np.radians(ra[k]), np.radians(de[k])
    U = np.array([np.cos(a0) * np.cos(d0), np.sin(a0) * np.cos(d0), np.sin(d0)])
    E = np.array([-np.sin(a0), np.cos(a0), 0])
    N = np.cross(U, E)
    state = lambda p: np.r_[o0 + p[2] * (U + p[0] * 1e-6 * E + p[1] * 1e-6 * N), p[3] * 1e-3 * E + p[4] * 1e-3 * N + p[5] * 1e-3 * U]

    def res(p, raw=False):
        q = predict(state(p), t0, T, O)
        x = np.c_[((q[:, 0] - ra + 180) % 360 - 180) * np.cos(np.radians(de)), q[:, 1] - de] * 3600
        return (q, x) if raw else (x / sg[:, None]).ravel()

    best = None
    for D in (38.0, 40.4, 43.0):
        for ve in (2.2, 2.6):
            f = least_squares(res, [0, 0, D, ve, 0, 0], x_scale=[1, 1, 1, .1, .1, .1], max_nfev=60)
            if best is None or f.cost < best.cost:
                best = f
    q, x = res(best.x, True)
    el = elements(state(best.x), t0)
    print(f"\n{label}: chi2 {2*best.cost:.1f} for {2*len(R)} coordinates, 6 parameters")
    print("  " + ", ".join(f"{k} {v:.8g}" for k, v in el.items()))
    for r, d, qq in zip(R, x, q):
        print(f"  {r['utc']:24s} {r['stn']}  dRA* {d[0]:+.3f}  dDec {d[1]:+.3f} arcsec  distance {qq[2]:.3f} au")


fit(lambda r: True, "All positions")
fit(lambda r: r["stn"] != "W84", "Without DECam")
