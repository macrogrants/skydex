"""Core astrometry / orbit utilities for the Rubin TNO precovery search.

Frames: barycentric ICRF (equatorial), au, days, TDB.
Ephemeris: JPL DE440 (de440s.bsp via jplephem) for Earth and Sun.
Observatories: MPC ObsCodes parallax constants -> astropy GCRS positions.

Two-body propagation uses a barycentric Keplerian with mu = GM_sun * (1 + sum of
planet mass ratios), a good approximation for distant objects; refined fits use
ASSIST N-body (see nbody.py).
"""
import os
import re
import numpy as np

GM_SUN = 2.9591220828559115e-04  # au^3/d^2
PLANET_MASS_RATIO = (1 / 6023600.0 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708.0 +
                     1 / 1047.3486 + 1 / 3497.898 + 1 / 22902.98 + 1 / 19412.24)
MU_BARY = GM_SUN * (1.0 + PLANET_MASS_RATIO)
C_AUD = 173.1446326846693  # speed of light, au/day
AU_KM = 149597870.7
R_EARTH_KM = 6378.137
ARCSEC = np.pi / 180 / 3600

DATA_DIR = os.environ.get("RTP_DATA", "./data")
_KERNEL = None


def kernel():
    global _KERNEL
    if _KERNEL is None:
        from jplephem.spk import SPK
        _KERNEL = SPK.open(os.path.join(DATA_DIR, "ephem", "de440s.bsp"))
    return _KERNEL


def earth_bary(jd_tdb):
    """Barycentric Earth position (au) and velocity (au/d) at TDB JD (array)."""
    k = kernel()
    jd = np.atleast_1d(np.asarray(jd_tdb, float))
    p1, v1 = k[0, 3].compute_and_differentiate(jd)
    p2, v2 = k[3, 399].compute_and_differentiate(jd)
    pos = (p1 + p2).T / AU_KM
    vel = (v1 + v2).T / AU_KM  # km/day -> au/day
    return pos, vel


def sun_bary(jd_tdb):
    k = kernel()
    jd = np.atleast_1d(np.asarray(jd_tdb, float))
    p, v = k[0, 10].compute_and_differentiate(jd)
    return p.T / AU_KM, v.T / AU_KM


# ---------------------------------------------------------------- observatories
_OBSCODES = None


def obscodes():
    global _OBSCODES
    if _OBSCODES is None:
        _OBSCODES = {}
        path = os.path.join(DATA_DIR, "mpc", "ObsCodes.html")
        with open(path, encoding="latin-1") as f:
            for line in f:
                m = re.match(r"^([0-9A-Z]{3}) (.{9})(.{8})(.{9})(.*)$", line.rstrip("\n"))
                if not m:
                    continue
                code = m.group(1)
                try:
                    lon = float(m.group(2)); rc = float(m.group(3)); rs = float(m.group(4))
                except ValueError:
                    _OBSCODES[code] = None  # space-based / roving
                    continue
                _OBSCODES[code] = (lon, rc, rs)
    return _OBSCODES


def observer_bary(code, jd_utc, jd_tdb, sat_geo_au=None):
    """Barycentric position/velocity of observatory `code` (au, au/d).

    For space-based observers pass sat_geo_au (N,3) geocentric positions.
    """
    jd_tdb = np.atleast_1d(jd_tdb)
    epos, evel = earth_bary(jd_tdb)
    if sat_geo_au is not None:
        return epos + np.asarray(sat_geo_au), evel
    oc = obscodes().get(code)
    if code == "500" or oc is None:
        return epos, evel
    from astropy.coordinates import EarthLocation
    from astropy.time import Time
    import astropy.units as u
    lon, rc, rs = oc
    lam = np.radians(lon)
    x = rc * np.cos(lam) * R_EARTH_KM
    y = rc * np.sin(lam) * R_EARTH_KM
    z = rs * R_EARTH_KM
    loc = EarthLocation.from_geocentric(x * u.km, y * u.km, z * u.km)
    t = Time(np.atleast_1d(jd_utc), format="jd", scale="utc")
    p, v = loc.get_gcrs_posvel(t)
    gp = p.xyz.to_value(u.km).T / AU_KM
    gv = v.xyz.to_value(u.km / u.day).T / AU_KM
    return epos + gp, evel + gv


# ---------------------------------------------------------------- two-body
try:
    import numba
    _njit = numba.njit(cache=True, fastmath=False)
except ImportError:  # pragma: no cover
    numba = None
    def _njit(f):
        return f


@_njit
def _stumpff_s(z):
    if z > 1e-8:
        sz = np.sqrt(z)
        return (1 - np.cos(sz)) / z, (sz - np.sin(sz)) / (sz * sz * sz)
    elif z < -1e-8:
        sz = np.sqrt(-z)
        if sz > 700:
            return np.inf, np.inf
        return (np.cosh(sz) - 1) / (-z), (np.sinh(sz) - sz) / (sz * sz * sz)
    return 0.5 - z / 24 + z * z / 720, 1.0 / 6 - z / 120 + z * z / 5040


@_njit
def _kepler_loop(r0, v0, dt, mu, out_r, out_v):
    smu = np.sqrt(mu)
    n = r0.shape[0]
    for k in range(n):
        x0, y0, z0 = r0[k, 0], r0[k, 1], r0[k, 2]
        vx, vy, vz = v0[k, 0], v0[k, 1], v0[k, 2]
        r0n = np.sqrt(x0 * x0 + y0 * y0 + z0 * z0)
        vr0 = (x0 * vx + y0 * vy + z0 * vz) / r0n
        alpha = 2.0 / r0n - (vx * vx + vy * vy + vz * vz) / mu
        t = dt[k]
        if abs(alpha) > 1e-6:
            chi = smu * abs(alpha) * t
        else:
            chi = smu * t / r0n
        if alpha > 0 and abs(chi) > 0:
            pass
        ok = True
        for it in range(60):
            z = alpha * chi * chi
            c, s = _stumpff_s(z)
            if not np.isfinite(c):
                ok = False
                break
            f = (r0n * vr0 / smu) * chi * chi * c + (1 - alpha * r0n) * chi ** 3 * s + r0n * chi - smu * t
            fp = (r0n * vr0 / smu) * chi * (1 - alpha * chi * chi * s) + (1 - alpha * r0n) * chi * chi * c + r0n
            d = f / fp
            chi = chi - d
            if abs(d) < 1e-12 * (1 + abs(chi)):
                break
        if not ok or not np.isfinite(chi):
            for j in range(3):
                out_r[k, j] = np.nan; out_v[k, j] = np.nan
            continue
        z = alpha * chi * chi
        c, s = _stumpff_s(z)
        fl = 1 - chi * chi / r0n * c
        gl = t - chi ** 3 / smu * s
        rx = fl * x0 + gl * vx; ry = fl * y0 + gl * vy; rz = fl * z0 + gl * vz
        rn = np.sqrt(rx * rx + ry * ry + rz * rz)
        fd = smu / (rn * r0n) * (alpha * chi ** 3 * s - chi)
        gd = 1 - chi * chi / rn * c
        out_r[k, 0] = rx; out_r[k, 1] = ry; out_r[k, 2] = rz
        out_v[k, 0] = fd * x0 + gd * vx; out_v[k, 1] = fd * y0 + gd * vy; out_v[k, 2] = fd * z0 + gd * vz


def kepler_prop(r0, v0, dt, mu=MU_BARY):
    """Universal-variable two-body propagation (numba loop).

    r0, v0: (N,3); dt: (N,) or scalar days. Returns r, v (N,3); NaN where it fails.
    """
    r0 = np.ascontiguousarray(np.atleast_2d(r0), dtype=np.float64)
    v0 = np.ascontiguousarray(np.atleast_2d(v0), dtype=np.float64)
    dt = np.ascontiguousarray(np.broadcast_to(np.asarray(dt, float), (r0.shape[0],)), dtype=np.float64)
    out_r = np.empty_like(r0); out_v = np.empty_like(v0)
    _kepler_loop(r0, v0, dt, float(mu), out_r, out_v)
    return out_r, out_v


def radec_from_vec(vec):
    x, y, z = vec[..., 0], vec[..., 1], vec[..., 2]
    ra = np.arctan2(y, x) % (2 * np.pi)
    dec = np.arctan2(z, np.hypot(x, y))
    return ra, dec


def unitvec(ra, dec):
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def predict_radec(r0, v0, t0, t_obs, R_obs, mu=MU_BARY, return_dist=False):
    """Astrometric RA/Dec (rad) of a two-body orbit seen from R_obs at t_obs (TDB JD).

    r0, v0: (N,3) states at epoch t0 (scalar or (N,)), t_obs (N,), R_obs (N,3).
    Light-time is iterated (object position at emission time minus observer at
    reception time), which is the convention of astrometric positions.
    """
    tau = np.zeros(len(t_obs))
    for _ in range(3):
        r, v = kepler_prop(r0, v0, t_obs - tau - t0, mu)
        rho = r - R_obs
        d = np.linalg.norm(rho, axis=1)
        tau = d / C_AUD
    ra, dec = radec_from_vec(rho)
    if return_dist:
        return ra, dec, d, r
    return ra, dec


def state_from_attributable(att, rho, rhodot, R0, V0):
    """att = (alpha, delta, alphadot, deltadot) [rad, rad/day]; rho, rhodot [au, au/d].

    All may be arrays (N,). Returns barycentric r, v (N,3).
    """
    a, d, ad, dd = [np.atleast_1d(x) for x in att]
    rho = np.atleast_1d(rho); rhodot = np.atleast_1d(rhodot)
    u = unitvec(a, d)
    ua = np.stack([-np.cos(d) * np.sin(a), np.cos(d) * np.cos(a), np.zeros_like(a)], -1)
    ud = np.stack([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)], -1)
    r = R0 + rho[:, None] * u
    v = V0 + rhodot[:, None] * u + rho[:, None] * (ad[:, None] * ua + dd[:, None] * ud)
    return r, v


def helio_elements(r_bary, v_bary, jd_tdb):
    """Heliocentric osculating a, e, i(deg), q for barycentric states (N,3)."""
    sp, sv = sun_bary(jd_tdb)
    r = r_bary - sp; v = v_bary - sv
    return elements(r, v, GM_SUN)


def elements(r, v, mu):
    r = np.atleast_2d(r); v = np.atleast_2d(v)
    rn = np.linalg.norm(r, axis=1); vn2 = np.einsum("ij,ij->i", v, v)
    h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    energy = vn2 / 2 - mu / rn
    a = -mu / (2 * energy)
    evec = np.cross(v, h) / mu - r / rn[:, None]
    e = np.linalg.norm(evec, axis=1)
    # inclination w.r.t. ecliptic
    eps = np.radians(23.43929111)
    hz_ecl = -np.sin(eps) * h[:, 1] + np.cos(eps) * h[:, 2]
    inc = np.degrees(np.arccos(np.clip(hz_ecl / hn, -1, 1)))
    q = hn ** 2 / mu / (1 + e)
    return dict(a=a, e=e, i=inc, q=q, energy=energy)


def sky_sep(ra1, dec1, ra2, dec2):
    """Angular separation (rad), haversine."""
    s = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return 2 * np.arcsin(np.sqrt(np.clip(s, 0, 1)))


def tangent_offsets(ra, dec, ra0, dec0):
    """Gnomonic offsets (xi, eta) in rad of (ra,dec) about (ra0,dec0)."""
    cosc = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / cosc
    eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / cosc
    return xi, eta
