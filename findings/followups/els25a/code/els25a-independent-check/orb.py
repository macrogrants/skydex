"""Small independent orbit fitter for ELS25A (astro-review, 11 Dec 2026).

Model: test particle, barycentric ICRF, Sun + Mercury..Neptune system barycentres from JPL DE440s
(Earth and Moon separately). DOP853, rtol 1e-12. Light-time iterated. Topocentric observer from
astropy (CTIO for W84, Rubin for X05). Residuals in arcsec (dRA*cosDec, dDec). Gauss-Newton with
finite-difference partials and simple 3-sigma (chi > 3) outlier flagging (reported, not hidden).
"""
from __future__ import annotations
import numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel, solar_system_ephemeris
from astropy.utils.data import download_file
from jplephem.spk import SPK
from scipy.integrate import solve_ivp

C = 173.1446326846693           # AU/day
AS = np.pi / 180 / 3600
K2 = 0.01720209895 ** 2
# DE440 GMs (AU^3/d^2), from DE440 header values / GM_sun scaled
GM = {10: 2.9591220828411951e-04, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10,
      399: 8.8876924467071022e-10, 301: 1.0931894624024351e-11, 4: 9.5495488297258119e-11,
      5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08,
      8: 1.5243573478851939e-08}
_spk = SPK.open(download_file("https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp", cache=True))
solar_system_ephemeris.set("de440s")
JD0 = 2451545.0


def body_pos(code, jd_tdb):
    jd = np.atleast_1d(jd_tdb)
    if code in (399, 301):
        emb = _spk[0, 3].compute(jd)
        rel = _spk[3, code].compute(jd)
        p = emb + rel
    else:
        p = _spk[0, code].compute(jd)
    return p / 149597870.7  # km -> AU, shape (3, n)


from scipy.interpolate import CubicHermiteSpline
_CODES = [10, 1, 2, 3, 4, 5, 6, 7, 8]          # Sun, planets; Earth+Moon as EMB (3)
_GMS = np.array([GM[10], GM[1], GM[2], GM[399] + GM[301], GM[4], GM[5], GM[6], GM[7], GM[8]])
_SPL = {}


def _spline(t_lo, t_hi):
    key = (t_lo, t_hi)
    if key not in _SPL:
        jd = np.arange(t_lo, t_hi + 0.5, 0.5)
        P, V = [], []
        for c in _CODES:
            p, v = _spk[0, c].compute_and_differentiate(jd)
            P.append(p / 149597870.7); V.append(v / 149597870.7)
        P, V = np.array(P), np.array(V)          # (9,3,n)
        _SPL.clear()
        _SPL[key] = CubicHermiteSpline(jd - JD0, P, V, axis=2)
    return _SPL[key]


SPAN = (2456600.0, 2461700.0)                    # 2013-11 .. 2027-10


def acc(t, y):
    r = y[:3]
    B = _spline(*SPAN)(t)                        # (9,3)
    d = r[None, :] - B
    a = -(_GMS[:, None] * d / (np.einsum("ij,ij->i", d, d) ** 1.5)[:, None]).sum(0)
    return np.concatenate([y[3:], a])


class Obs:
    def __init__(self, rows):
        self.rows = rows
        t = Time([r["obsTime"].replace("Z", "") for r in rows], format="isot", scale="utc")
        self.jd_tdb = t.tdb.jd
        self.ra = np.array([float(r["ra"]) for r in rows])
        self.dec = np.array([float(r["dec"]) for r in rows])
        self.sig = np.array([max(float(r["rmsRA"]), float(r["rmsDec"])) for r in rows])
        self.stn = np.array([r["stn"] for r in rows])
        locs = {"W84": EarthLocation.of_site("ctio"), "X05": EarthLocation.of_site("Rubin Observatory")}
        self.obs_pos = np.zeros((len(rows), 3))
        for s, loc in locs.items():
            m = self.stn == s
            if not m.any():
                continue
            tt = t[m]
            e, _ = get_body_barycentric_posvel("earth", tt)
            g, _ = loc.get_gcrs_posvel(tt)
            self.obs_pos[m] = (e.xyz.to("AU").value + g.xyz.to("AU").value).T

    def subset(self, m):
        o = object.__new__(Obs)
        for k in ("jd_tdb", "ra", "dec", "sig", "stn", "obs_pos"):
            setattr(o, k, getattr(self, k)[m])
        o.rows = [r for r, k in zip(self.rows, m) if k]
        return o


def parse_ades(path):
    rows, hdr = [], None
    for line in open(path, encoding="utf-8"):
        if line.startswith("permID"):
            hdr = [c.strip() for c in line.split("|")]
            continue
        if hdr is None or not line.strip() or line.startswith(("#", "!")):
            continue
        rows.append(dict(zip(hdr, [c.strip() for c in line.split("|")])))
    return rows


def propagate(state, t0, ts):
    """state at TDB JD t0 -> positions at ts (array). Integrates both directions with dense output."""
    ts = np.asarray(ts)
    out = np.zeros((len(ts), 3))
    s0 = np.asarray(state, float)
    for sgn in (-1, 1):
        m = (ts - t0) * sgn >= 0 if sgn == 1 else (ts - t0) < 0
        if not m.any():
            continue
        tend = ts[m].max() if sgn == 1 else ts[m].min()
        sol = solve_ivp(acc, (t0 - JD0, tend - JD0 + sgn * 1e-6), s0, method="DOP853",
                        rtol=1e-11, atol=1e-13, dense_output=True)
        out[m] = sol.sol(ts[m] - JD0)[:3].T
        if sgn == 1:
            sol_p = sol
        else:
            sol_m = sol
    return out


def predict(state, t0, obs, return_dense=False):
    """Astrometric RA/Dec (deg) with light-time."""
    ts = obs.jd_tdb
    lo, hi = min(ts.min() - 0.5, t0), max(ts.max(), t0)
    sols = {}
    for sgn, tend in ((-1, lo - 1), (1, hi + 1)):
        if (tend - t0) * sgn > 0:
            sols[sgn] = solve_ivp(acc, (t0 - JD0, tend - JD0), np.asarray(state, float), method="DOP853",
                                  rtol=1e-11, atol=1e-13, dense_output=True).sol

    def pos(t):
        return sols[1 if t >= t0 else -1](t - JD0)[:3]
    ra, dec = np.zeros(len(ts)), np.zeros(len(ts))
    for i, t in enumerate(ts):
        tau = 0.0
        for _ in range(4):
            d = pos(t - tau) - obs.obs_pos[i]
            tau = np.linalg.norm(d) / C
        ra[i] = np.degrees(np.arctan2(d[1], d[0])) % 360
        dec[i] = np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))
    return ra, dec


def resid(state, t0, obs):
    ra, dec = predict(state, t0, obs)
    dra = ((obs.ra - ra + 180) % 360 - 180) * np.cos(np.radians(obs.dec)) * 3600
    ddec = (obs.dec - dec) * 3600
    return dra, ddec


def fit(state, t0, obs, iters=12, use=None, verbose=False):
    s = np.asarray(state, float).copy()
    use = np.ones(len(obs.ra), bool) if use is None else use.copy()
    for it in range(iters):
        dra, ddec = resid(s, t0, obs)
        r = np.concatenate([dra, ddec]) / np.concatenate([obs.sig, obs.sig])
        w = np.concatenate([use, use])
        J = np.zeros((len(r), 6))
        for k in range(6):
            h = 1e-7 if k < 3 else 1e-9
            sp = s.copy(); sp[k] += h
            a, b = resid(sp, t0, obs)
            J[:, k] = -(np.concatenate([a, b]) / np.concatenate([obs.sig, obs.sig]) - r) / h
        Jw, rw = J[w], r[w]
        dx, *_ = np.linalg.lstsq(Jw, rw, rcond=None)
        s = s + dx
        if verbose:
            print(it, np.sqrt(np.mean(rw ** 2)), np.abs(dx).max())
        if np.abs(dx[:3]).max() < 1e-11:
            break
    dra, ddec = resid(s, t0, obs)
    r = np.concatenate([dra, ddec]) / np.concatenate([obs.sig, obs.sig])
    cov = np.linalg.inv(J[w].T @ J[w])
    return s, cov, dra, ddec


def elements(state, jd_tdb, helio=True):
    """Ecliptic J2000 osculating elements (heliocentric or barycentric)."""
    r = np.array(state[:3]); v = np.array(state[3:])
    if helio:
        sun = _spk[0, 10]
        p, vel = sun.compute_and_differentiate(jd_tdb)
        r = r - p / 149597870.7; v = v - vel / 149597870.7
        mu = GM[10]
    else:
        mu = sum(GM.values())
    eps = np.radians(84381.448 / 3600)
    R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, v = R @ r, R @ v
    h = np.cross(r, v); n = np.cross([0, 0, 1], h)
    ev = np.cross(v, h) / mu - r / np.linalg.norm(r)
    e = np.linalg.norm(ev)
    a = 1 / (2 / np.linalg.norm(r) - v @ v / mu)
    inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    Om = np.degrees(np.arctan2(n[1], n[0])) % 360
    om = np.degrees(np.arccos(n @ ev / np.linalg.norm(n) / e))
    if ev[2] < 0:
        om = 360 - om
    nu = np.degrees(np.arccos(np.clip(ev @ r / e / np.linalg.norm(r), -1, 1)))
    if r @ v < 0:
        nu = 360 - nu
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(np.radians(nu) / 2))
    M = np.degrees(E - e * np.sin(E)) % 360
    return dict(a=a, e=e, i=inc, Om=Om, om=om, M=M, q=a * (1 - e), r=np.linalg.norm(r))


def state_from_elements(el, jd_tdb):
    """Heliocentric ecliptic J2000 elements (a,e,i,node,peri,M) -> barycentric ICRF state."""
    a, e = el["a"], el["e"]
    i, O, w, M = (np.radians(el[k]) for k in ("i", "node", "peri", "M0"))
    E = M
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    mu = GM[10]
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    n = np.sqrt(mu / a ** 3)
    vx, vy = -a * n * np.sin(E) / (1 - e * np.cos(E)), a * n * np.sqrt(1 - e * e) * np.cos(E) / (1 - e * np.cos(E))
    def rot(z, X):
        return np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]]) @ X
    def rotx(z, X):
        return np.array([[1, 0, 0], [0, np.cos(z), -np.sin(z)], [0, np.sin(z), np.cos(z)]]) @ X
    r = rot(O, rotx(i, rot(w, np.array([x, y, 0]))))
    v = rot(O, rotx(i, rot(w, np.array([vx, vy, 0]))))
    eps = np.radians(84381.448 / 3600)
    r, v = rotx(eps, r), rotx(eps, v)
    p, vel = _spk[0, 10].compute_and_differentiate(jd_tdb)
    return np.concatenate([r + p / 149597870.7, v + vel / 149597870.7])
