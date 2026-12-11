"""Shared helpers for the Roman-at-L2 moving-object work: spacecraft state from exposure metadata, two-body propagation,
orbit family consistent with one short-arc detection, and prediction of position/rate at another time as seen from Roman.
Units: au, days, ICRF equatorial axes, heliocentric. Angles on the sky: degrees; rates: arcsec/hour (E = RA*cos(Dec), N = Dec)."""
import os, glob, json, warnings, numpy as np, requests
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
AU = 149597870.7; MU = 0.01720209895 ** 2; CLIGHT = 173.1446326847; RATE = 206264.806 / 24.0     # rad/day -> arcsec/h
UA = {"User-Agent": "python-requests"}; CACHE = "work/movers/l2_state_cache.json"
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

def exp_meta(prog, exp, filt):
    """mid-exposure Time, ephemeris Time (UTC), barycentric r (km), v (km/s) from the exposure's L2 wcs file metadata"""
    k = "meta|%s|%s" % (exp, filt)
    if k not in _cache:
        f = sorted(glob.glob("work/transients/wcs/%s/%s_wfi*_%s_wcs.asdf" % (prog, exp, filt)))[0]
        with asdf.open(f) as af:
            m = af["roman"]["meta"]; e = m["ephemeris"]; t0 = Time(str(m["exposure"]["start_time"])); t1 = Time(str(m["exposure"]["end_time"]))
            _cache[k] = dict(mid=(t0 + (t1 - t0) / 2).mjd, eph=float(e["time"]), r=[float(e["spatial_x"]), float(e["spatial_y"]), float(e["spatial_z"])],
                             v=[float(e["velocity_x"]), float(e["velocity_y"]), float(e["velocity_z"])], type=str(e["type"]))
            json.dump(_cache, open(CACHE, "w"))
    c = _cache[k]; return Time(c["mid"], format="mjd", scale="utc"), Time(c["eph"], format="mjd", scale="utc"), np.array(c["r"]), np.array(c["v"])

def sun_bary(t):
    """barycentric ICRF state of the Sun (km, km/s): JPL Horizons (cached per 0.01 d), astropy built-in ephemeris as fallback"""
    k = "sun|%.2f" % t.mjd
    if k not in _cache:
        try:
            tt = Time(round(t.mjd, 2), format="mjd", scale="utc")
            r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND="'10'", OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER="'500@0'",
                             TLIST="'%.9f'" % tt.tdb.jd, REF_PLANE="FRAME", REF_SYSTEM="ICRF", VEC_TABLE="2", OUT_UNITS="KM-S", CSV_FORMAT="YES"), headers=UA, timeout=120); r.raise_for_status()
            s = r.text; v = [float(x) for x in s[s.index("$$SOE") + 5:s.index("$$EOE")].strip().split(",")[2:8]]; _cache[k] = dict(r=v[:3], v=v[3:], src="horizons")
        except Exception:
            tt = Time(round(t.mjd, 2), format="mjd", scale="utc"); p, v = get_body_barycentric_posvel("sun", tt)
            _cache[k] = dict(r=list(p.xyz.to_value("km")), v=list(v.xyz.to_value("km/s")), src="astropy")
        json.dump(_cache, open(CACHE, "w"))
    c = _cache[k]; dt = (t.mjd - round(t.mjd, 2)) * 86400.0
    return np.array(c["r"]) + np.array(c["v"]) * dt, np.array(c["v"])

def roman_helio(prog, exp, filt, t):
    """Roman heliocentric state (au, au/d) at UTC Time t, extrapolated linearly from the exposure's ephemeris record"""
    _, te, rb, vb = exp_meta(prog, exp, filt); dt = (t - te).to_value("s"); rs, vs = sun_bary(t)
    return (rb + vb * dt - rs) / AU, (vb - vs) * 86400.0 / AU

def _stumpff(z):
    C = np.empty_like(z); S = np.empty_like(z); p = z > 1e-6; n = z < -1e-6; o = ~(p | n)
    sz = np.sqrt(z[p]); C[p] = (1 - np.cos(sz)) / z[p]; S[p] = (sz - np.sin(sz)) / sz ** 3
    sn = np.sqrt(-z[n]); C[n] = (np.cosh(sn) - 1) / -z[n]; S[n] = (np.sinh(sn) - sn) / sn ** 3
    C[o] = 0.5 - z[o] / 24; S[o] = 1 / 6.0 - z[o] / 120
    return C, S

def kepler(r0, v0, dt, mu=MU):
    """two-body propagation by universal variables; r0, v0: (N,3); dt: (N,) days (may be negative). returns r, v"""
    r0 = np.atleast_2d(r0).astype(float); v0 = np.atleast_2d(v0).astype(float); dt = np.broadcast_to(np.asarray(dt, float), (len(r0),)).copy()
    r0n = np.linalg.norm(r0, axis=1); vr0 = (r0 * v0).sum(1) / r0n; alpha = 2 / r0n - (v0 * v0).sum(1) / mu; sm = np.sqrt(mu)
    chi = sm * np.abs(alpha) * dt
    chi = np.where(np.abs(alpha) < 1e-9, sm * dt / r0n, chi)
    for _ in range(60):
        z = alpha * chi ** 2; C, S = _stumpff(z)
        F = r0n * vr0 / sm * chi ** 2 * C + (1 - alpha * r0n) * chi ** 3 * S + r0n * chi - sm * dt
        dF = r0n * vr0 / sm * chi * (1 - z * S) + (1 - alpha * r0n) * chi ** 2 * C + r0n
        step = F / dF; chi = chi - step
        if np.nanmax(np.abs(step)) < 1e-11: break
    z = alpha * chi ** 2; C, S = _stumpff(z)
    f = 1 - chi ** 2 / r0n * C; g = dt - chi ** 3 * S / sm; r = f[:, None] * r0 + g[:, None] * v0; rn = np.linalg.norm(r, axis=1)
    fd = sm / (rn * r0n) * (alpha * chi ** 3 * S - chi); gd = 1 - chi ** 2 / rn * C
    return r, fd[:, None] * r0 + gd[:, None] * v0

def basis(ra, dec):
    a, d = np.radians(ra), np.radians(dec)
    n = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]); e = np.array([-np.sin(a), np.cos(a), 0.0]); nn = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    return n, e, nn

def state_from_obs(ra, dec, rateE, rateN, delta, rdot, R, V):
    """heliocentric state of the body at emission time, from an observation (ra, dec deg; rates arcsec/h; delta au; rdot au/d)
    made from heliocentric observer state R, V. Vectorised over delta/rdot/rates. Emission time = t_obs - delta/c."""
    n, e, nn = basis(ra, dec); delta = np.asarray(delta, float)
    r = R[None, :] + delta[:, None] * n[None, :]
    v = V[None, :] + np.asarray(rdot)[:, None] * n[None, :] + (delta * np.asarray(rateE) / RATE)[:, None] * e[None, :] + (delta * np.asarray(rateN) / RATE)[:, None] * nn[None, :]
    return r, v

def bound_rdot_range(ra, dec, rateE, rateN, delta, R, V, mu=MU):
    """interval of line-of-sight velocity (au/d) for which the heliocentric orbit is bound; (nan, nan) if none"""
    n, e, nn = basis(ra, dec); delta = np.asarray(delta, float)
    w = V[None, :] + (delta * np.asarray(rateE) / RATE)[:, None] * e[None, :] + (delta * np.asarray(rateN) / RATE)[:, None] * nn[None, :]   # velocity without the radial part
    r = np.linalg.norm(R[None, :] + delta[:, None] * n[None, :], axis=1); b = w @ n; c = (w * w).sum(1) - 2 * mu / r; disc = b * b - c
    lo = np.where(disc > 0, -b - np.sqrt(np.abs(disc)), np.nan); hi = np.where(disc > 0, -b + np.sqrt(np.abs(disc)), np.nan)
    return lo, hi

def predict(r, v, t_emit0, t1, R1, V1):
    """apparent (light-time corrected) position and rate at observer time t1 [MJD] seen from heliocentric observer state R1, V1.
    r, v: state at emission times t_emit0 [MJD array]. returns ra, dec (deg), rateE, rateN (arcsec/h), delta (au), rdot (au/d)"""
    lt = np.linalg.norm(r - R1[None, :], axis=1) / CLIGHT
    for _ in range(3):
        rr, vv = kepler(r, v, (t1 - lt) - t_emit0); d = rr - R1[None, :]; delta = np.linalg.norm(d, axis=1); lt = delta / CLIGHT
    u = d / delta[:, None]; dec = np.degrees(np.arcsin(u[:, 2])); ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360
    rel = vv - V1[None, :]; rdot = (rel * u).sum(1); perp = (rel - rdot[:, None] * u) / delta[:, None]
    a, dd = np.radians(ra), np.radians(dec); e = np.c_[-np.sin(a), np.cos(a), np.zeros_like(a)]; nn = np.c_[-np.sin(dd) * np.cos(a), -np.sin(dd) * np.sin(a), np.cos(dd)]
    return ra, dec, (perp * e).sum(1) * RATE, (perp * nn).sum(1) * RATE, delta, rdot

def elements(r, v, mu=MU):
    """a (au), e, i (deg, ecliptic), q (au) from heliocentric equatorial state vectors (N,3)"""
    eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r = np.atleast_2d(r) @ Rm.T; v = np.atleast_2d(v) @ Rm.T; rn = np.linalg.norm(r, axis=1); v2 = (v * v).sum(1)
    a = 1 / (2 / rn - v2 / mu); h = np.cross(r, v); ev = np.cross(v, h) / mu - r / rn[:, None]; e = np.linalg.norm(ev, axis=1)
    inc = np.degrees(np.arccos(h[:, 2] / np.linalg.norm(h, axis=1)))
    return a, e, inc, a * (1 - e)

def _hms(ra): h = (ra % 360) / 15 + 1e-9; return "%02d-%02d-%05.2f" % (int(h), int(h * 60) % 60, (h * 3600) % 60)
def _dms(d): s = "M" if d < 0 else ""; d = abs(d) + 1e-9; return s + "%02d-%02d-%04.1f" % (int(d), int(d * 60) % 60, (d * 3600) % 60)

def sb_ident(ra, dec, t, hw, R, V, cache):
    """JPL sb_ident (two-pass) for an observer with heliocentric ICRF state R (au), V (au/d) at UTC Time t; box half-width hw deg.
    returns DataFrame(name, ra, dec, V, ra_rate, dec_rate [arcsec/h]) or None on failure; raw JSON cached in `cache`"""
    import time, datetime, pandas as pd
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    if os.path.exists(cache): j = json.load(open(cache))
    else:
        p = {"obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"), "fov-ra-center": _hms(ra), "fov-dec-center": _dms(dec), "fov-ra-hwidth": hw, "fov-dec-hwidth": hw,
             "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false", "xobs-hel": ",".join("%.12E" % v for v in list(R) + list(V))}
        j = None
        for attempt in range(3):
            try:
                r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=p, headers=UA, timeout=(30, 900)); r.raise_for_status(); j = r.json(); break
            except Exception as e:
                print("   sb_ident attempt %d FAILED: %s" % (attempt + 1, repr(e)[:150]), flush=True); time.sleep(20)
        if j is None: return None
        j["_query_time_utc"] = datetime.datetime.utcnow().isoformat(); j["_params"] = p; json.dump(j, open(cache, "w"))
    import re as _re
    def f(s):          # magnitudes of comets carry a letter (e.g. '23.4N', '18.1T')
        try: return float(_re.sub(r"[A-Za-z]+$", "", str(s).strip()))
        except Exception: return np.nan
    rows = []
    for o in j.get("data_second_pass") or []:
        c = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg))
        rows.append(dict(name=o[0], ra=c.ra.deg, dec=c.dec.deg, V=f(o[6]), ra_rate=f(o[7]) if len(o) > 7 else np.nan, dec_rate=f(o[8]) if len(o) > 8 else np.nan))
    return pd.DataFrame(rows, columns=["name", "ra", "dec", "V", "ra_rate", "dec_rate"])
