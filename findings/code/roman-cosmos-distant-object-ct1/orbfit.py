"""Small orbit-fitting library for the linkage test (32_linkage.py).
Dynamical model: barycentric N-body. Test particle attracted by the Sun, Mercury, Venus, Earth-Moon barycentre (one point mass),
Mars, Jupiter, Saturn, Uranus, Neptune; positions of the perturbers from astropy's built-in analytic ephemeris (erfa epv00 for
the Earth/Sun, plan94 for the planets), cubic-spline interpolated on a 1-day grid. No relativity, no asteroids, no Pluto.
Integrator: scipy DOP853, rtol 1e-11. Light-time: first-order correction with the acceleration term (error < 1e-8 au).
Observer positions: ground sites = astropy built-in Earth barycentric position + site vector from the MPC parallax constants
(ITRS -> GCRS with astropy, IERS-B bundled table, no download); Roman = barycentric ephemeris in the exposure metadata.
Units: au, days (TDB), barycentric ICRS axes. Angles in degrees, rates in arcsec/hour.
Parameterisation of an orbit: attributable at epoch t0 as seen from a fixed reference point (Rref, Vref):
   p = (alpha [rad], delta [rad], alpha_dot*cos(delta) [rad/d], delta_dot [rad/d], rho [au], rho_dot [au/d])."""
import os, json, re, warnings, numpy as np
warnings.simplefilter("ignore")
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.auto_max_age = None
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel, get_body_barycentric, EarthLocation, solar_system_ephemeris
import astropy.units as u
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
K2 = 0.01720209895 ** 2; AU = 149597870.7; CL = 173.1446326847; RATE = 206264.806 / 24.0; ASEC = 206264.806
BODIES = ["sun", "mercury", "venus", "earth-moon-barycenter", "mars", "jupiter", "saturn", "uranus", "neptune"]
GM = K2 * np.array([1.0, 1 / 6023600.0, 1 / 408523.71, 1 / 328900.56, 1 / 3098708.0, 1 / 1047.3486, 1 / 3497.898, 1 / 22902.98, 1 / 19412.24]); GMTOT = GM.sum()

class Ephem:
    """perturber positions (barycentric, au) as cubic splines of TDB MJD"""
    def __init__(self, t0, t1, step=1.0):
        self.t = np.arange(t0 - 8, t1 + 8 + step, step); tt = Time(self.t, format="mjd", scale="tdb")
        with solar_system_ephemeris.set("builtin"):
            P = np.stack([get_body_barycentric(b, tt).xyz.to_value("au").T for b in BODIES], axis=1)     # (nt, nb, 3)
        self.sp = CubicSpline(self.t, P.reshape(len(self.t), -1)); self.t0, self.t1 = self.t[0], self.t[-1]
    def pos(self, t): return self.sp(t).reshape(len(BODIES), 3)

def _rhs(t, y, eph, n):
    r = y[:3 * n].reshape(n, 3); P = eph.pos(t); a = np.zeros_like(r)
    for b in range(len(GM)):
        d = P[b][None, :] - r; a += GM[b] * d / (np.einsum("ij,ij->i", d, d) ** 1.5)[:, None]
    return np.concatenate([y[3 * n:], a.ravel()])

def accel(eph, t, r):
    P = eph.pos(t); a = np.zeros_like(r)
    for b in range(len(GM)):
        d = P[b][None, :] - r; a += GM[b] * d / (np.einsum("ij,ij->i", d, d) ** 1.5)[:, None]
    return a

def propagate(eph, r0, v0, t0, times, rtol=1e-11):
    """N particles (r0, v0: (N,3)) from TDB MJD t0 to each of `times` (any order). returns r, v of shape (nt, N, 3)"""
    r0 = np.atleast_2d(r0); v0 = np.atleast_2d(v0); n = len(r0); times = np.asarray(times, float); y0 = np.concatenate([r0.ravel(), v0.ravel()])
    R = np.empty((len(times), n, 3)); V = np.empty((len(times), n, 3))
    for sgn in (1, -1):
        m = (times >= t0) if sgn > 0 else (times < t0)
        if not m.any(): continue
        tt = np.unique(times[m]); tt = tt if sgn > 0 else tt[::-1]
        if abs(tt[-1] - t0) < 1e-12: Y = np.repeat(y0[:, None], len(tt), 1)
        else:
            s = solve_ivp(_rhs, (t0, tt[-1]), y0, method="DOP853", t_eval=tt, rtol=rtol, atol=1e-13, args=(eph, n))
            if not s.success or s.y.shape[1] != len(tt): raise RuntimeError("integration failed: " + str(s.message))
            Y = s.y
        idx = np.searchsorted(tt if sgn > 0 else tt[::-1], times[m]); idx = idx if sgn > 0 else len(tt) - 1 - idx
        R[m] = Y[:3 * n, idx].T.reshape(-1, n, 3); V[m] = Y[3 * n:, idx].T.reshape(-1, n, 3)
    return R, V

def basis(a, d):
    n = np.stack([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)], -1); e = np.stack([-np.sin(a), np.cos(a), np.zeros_like(a)], -1)
    nn = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], -1); return n, e, nn

def state_from_attr(p, Rref, Vref):
    """p: (N,6) attributable + (rho, rho_dot) relative to the reference point -> barycentric r, v (N,3)"""
    p = np.atleast_2d(p); n, e, nn = basis(p[:, 0], p[:, 1]); rho = p[:, 4][:, None]
    return Rref[None, :] + rho * n, Vref[None, :] + p[:, 5][:, None] * n + rho * (p[:, 2][:, None] * e + p[:, 3][:, None] * nn)

def attr_from_state(r, v, Rref, Vref):
    d = r - Rref; rho = np.linalg.norm(d); n = d / rho; a = np.arctan2(n[1], n[0]); dl = np.arcsin(n[2]); _, e, nn = basis(np.array(a), np.array(dl)); w = v - Vref
    return np.array([a, dl, w @ e / rho, w @ nn / rho, rho, w @ n])

def observe(eph, r0, v0, t0, tobs, Robs, Vobs=None):
    """astrometric RA, Dec (rad) of N particles at observer times tobs (TDB MJD, (nt,)) from barycentric observer positions
    Robs (nt,3) [au]; if Vobs (nt,3) [au/d] is given also the apparent rates (rad/d: d(RA)cos(Dec), d(Dec)). shapes (nt, N)"""
    R, V = propagate(eph, r0, v0, t0, tobs); d = R - Robs[:, None, :]; lt = np.linalg.norm(d, axis=2) / CL
    A = np.stack([accel(eph, tobs[i], R[i]) for i in range(len(tobs))])
    for _ in range(2):
        Rr = R - V * lt[..., None] + 0.5 * A * lt[..., None] ** 2; d = Rr - Robs[:, None, :]; rho = np.linalg.norm(d, axis=2); lt = rho / CL
    u_ = d / rho[..., None]; ra = np.arctan2(u_[..., 1], u_[..., 0]) % (2 * np.pi); dec = np.arcsin(u_[..., 2])
    if Vobs is None: return ra, dec, rho
    Vr = V - A * lt[..., None]; rel = Vr - Vobs[:, None, :]; rd = np.einsum("tnk,tnk->tn", rel, u_); perp = (rel - rd[..., None] * u_) / rho[..., None]
    _, e, nn = basis(ra, dec); return ra, dec, rho, np.einsum("tnk,tnk->tn", perp, e), np.einsum("tnk,tnk->tn", perp, nn), rd

# ---------------------------------------------------------------- observers
_OBS = None
def obscode(code, path="work/transients/followup/mpc/ObsCodes.html"):
    global _OBS
    if _OBS is None:
        _OBS = {}
        for l in open(path):
            if len(l) > 30 and re.match(r"^[0-9A-Z][0-9A-Za-z]{2} ", l) and l[4:13].strip():
                try: _OBS[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
                except ValueError: pass
    return _OBS[code]

def earth_bary(t):
    with solar_system_ephemeris.set("builtin"): p, v = get_body_barycentric_posvel("earth", t)
    return p.xyz.to_value("au").T, v.xyz.to_value("au/d").T

def site_bary(code, t):
    """barycentric position (au) of an MPC ground site at astropy Times t (array)"""
    lon, rc, rs = obscode(code); Re = 6378.137
    loc = EarthLocation.from_geocentric(rc * Re * np.cos(np.radians(lon)) * u.km, rc * Re * np.sin(np.radians(lon)) * u.km, rs * Re * u.km)
    g, gv = loc.get_gcrs_posvel(t); pe, ve = earth_bary(t)
    return pe + g.xyz.to_value("au").T, ve + gv.xyz.to_value("au/d").T

def load_mpc(desig, d="work/transients/followup/mpc"):
    """published astrometry from the cached MPC get-obs reply -> dict of arrays (optical ground-based only; others listed in 'skipped')"""
    j = json.load(open("%s/obs_%s.json" % (d, desig.replace(" ", "_")))); j = j[0] if isinstance(j, list) else j; rows = []; skipped = []
    for o in j["ADES_DF"]:
        if o.get("deprecated") not in (None, "", "null") or o.get("ra") is None or o.get("dec") is None: skipped.append((o.get("stn"), "deprecated/no position")); continue
        try: obscode(o["stn"])
        except KeyError: skipped.append((o.get("stn"), "no ground parallax constants")); continue
        f = lambda k: float(o[k]) if o.get(k) not in (None, "") else np.nan
        rows.append((o["obstime"].rstrip("Z"), float(o["ra"]), float(o["dec"]), o["stn"], f("rmsra"), f("rmsdec"), f("mag"), o.get("band") or ""))
    rows.sort(); t = Time([r[0] for r in rows], scale="utc")
    out = dict(t=t, mjd=t.tdb.mjd, ra=np.array([r[1] for r in rows]), dec=np.array([r[2] for r in rows]), stn=np.array([r[3] for r in rows]), rmsra=np.array([r[4] for r in rows]),
               rmsdec=np.array([r[5] for r in rows]), mag=np.array([r[6] for r in rows]), band=np.array([r[7] for r in rows]), skipped=skipped)
    R = np.zeros((len(rows), 3)); V = np.zeros((len(rows), 3))
    for c in np.unique(out["stn"]):
        m = out["stn"] == c; R[m], V[m] = site_bary(c, t[m])
    out["R"] = R; out["V"] = V; return out

def elements_helio(eph, r, v, t):
    """heliocentric osculating a, e, i (ecliptic J2000, deg), q, Q from barycentric state at TDB MJD t"""
    with solar_system_ephemeris.set("builtin"): ps, vs = get_body_barycentric_posvel("sun", Time(t, format="mjd", scale="tdb"))
    r = np.atleast_2d(r) - ps.xyz.to_value("au"); v = np.atleast_2d(v) - vs.xyz.to_value("au/d"); eps = np.radians(23.4392911)
    Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); r = r @ Rm.T; v = v @ Rm.T; rn = np.linalg.norm(r, axis=1)
    a = 1 / (2 / rn - (v * v).sum(1) / K2); h = np.cross(r, v); ev = np.cross(v, h) / K2 - r / rn[:, None]; e = np.linalg.norm(ev, axis=1); inc = np.degrees(np.arccos(h[:, 2] / np.linalg.norm(h, axis=1)))
    node = np.degrees(np.arctan2(h[:, 0], -h[:, 1])) % 360; nvec = np.c_[-h[:, 1], h[:, 0], np.zeros(len(h))]; nn_ = np.linalg.norm(nvec, axis=1)
    argp = np.degrees(np.arccos(np.clip((nvec * ev).sum(1) / (nn_ * e), -1, 1))); argp = np.where(ev[:, 2] < 0, 360 - argp, argp)
    return dict(a=a, e=e, inc=inc, q=a * (1 - e), Q=a * (1 + e), node=node, argp=argp, r=rn)
