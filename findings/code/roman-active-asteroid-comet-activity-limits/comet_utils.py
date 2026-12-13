#!/usr/bin/env python3
"""Shared orbital mechanics, Roman L2 ephemeris, WCS polygon, and photometry helpers
for the `comets_new` autonomous discovery wave.

Enforces single-threaded BLAS/OpenMP BEFORE importing numpy/scipy.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import time
import warnings
from typing import Any

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import requests
from astropy.coordinates import get_body_barycentric_posvel
from astropy.time import Time

PROJECT_ROOT = pathlib.Path.cwd()
WORK_DIR = PROJECT_ROOT / "agy" / "comets_new" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "comets_new" / "code"
SKYDEX_DIR = PROJECT_ROOT / "agy" / "comets_new" / "skydex"
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))

from agy_lib import (
    GENERIC_UA,
    KEYS_TSV,
    VISIT_INDEX_CSV,
    ang_sep_arcsec,
    fetch_roman_file,
    grep_roman_keys,
    wait_for_load_gate,
)

AU_KM = 149597870.7
AU_CM = 1.495978707e13
MU = 0.01720209895 ** 2          # au^3 / day^2
CLIGHT = 173.1446326847          # au / day
RATE_AS_HR = 206264.806247 / 24.0  # rad/day -> arcsec/hr
EPS_RAD = math.radians(23.4392911)
COS_EPS = math.cos(EPS_RAD)
SIN_EPS = math.sin(EPS_RAD)
PIXEL_SCALE_ARCSEC = 0.11        # Roman WFI nominal plate scale

# Solar AB magnitudes in Roman WFI filters (Willmer 2018 / Roman WFI bandpasses)
SOLAR_AB_MAG = {
    "f062": -26.91,
    "f087": -27.09,
    "f106": -27.07,
    "f129": -26.92,
    "f146": -26.97,
    "f158": -26.64,
    "f184": -26.35,
    "f213": -26.07,
}

UA_HEADERS = {"User-Agent": GENERIC_UA}
_HTTP_SESS = requests.Session()
_HTTP_SESS.headers.update(UA_HEADERS)


def fetch_roman_fast(s3_key: str, dest: str | pathlib.Path, retries: int = 3, timeout: int = 120) -> pathlib.Path:
    """Keep-alive HTTPS download from Roman public S3 bucket (10x faster for small WCS/L4 files)."""
    dest_p = pathlib.Path(dest)
    if dest_p.exists() and dest_p.stat().st_size > 0:
        return dest_p
    dest_p.parent.mkdir(parents=True, exist_ok=True)
    tmp_p = dest_p.with_suffix(dest_p.suffix + f".part.{os.getpid()}")
    url = "https://stpubdata.s3.amazonaws.com/" + s3_key.lstrip("/")
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            with _HTTP_SESS.get(url, stream=True, timeout=timeout) as r:
                r.raise_for_status()
                with open(tmp_p, "wb") as fh:
                    for chunk in r.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            fh.write(chunk)
            tmp_p.replace(dest_p)
            return dest_p
        except Exception as exc:
            last_err = exc
            if tmp_p.exists():
                tmp_p.unlink(missing_ok=True)
            time.sleep(1.0 * attempt)
    raise RuntimeError(f"Failed to download {url}: {last_err}")

_SUN_CACHE_PATH = WORK_DIR / "cache_sun_bary.json"
_HORIZONS_CACHE_PATH = WORK_DIR / "cache_horizons_vecs.json"


def _load_json(p: pathlib.Path) -> dict:
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_json(p: pathlib.Path, obj: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj), encoding="utf-8")
    tmp.replace(p)


def abmag_from_njy(flux_njy: np.ndarray | float) -> np.ndarray | float:
    f = np.asarray(flux_njy, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = 31.4 - 2.5 * np.log10(f)
    return float(out) if np.ndim(flux_njy) == 0 else out


def njy_from_abmag(mag: float) -> float:
    return 10.0 ** ((31.4 - mag) / 2.5)


def mjysr_to_njy_per_px(pix_area_sr: float) -> float:
    """Convert surface brightness in MJy/sr to nJy per pixel:
    1 MJy = 1e6 Jy = 1e15 nJy.
    """
    return 1e15 * pix_area_sr


def afrho_cm(flux_coma_njy: float, filt: str, r_h_au: float, delta_au: float, rho_arcsec: float) -> float:
    """A'Hearn et al. (1984) Af*rho in cm from coma flux in nJy inside aperture radius rho_arcsec."""
    if flux_coma_njy <= 0 or r_h_au <= 0 or delta_au <= 0 or rho_arcsec <= 0:
        return 0.0
    m_coma = abmag_from_njy(flux_coma_njy)
    m_sun = SOLAR_AB_MAG.get(filt.lower(), -26.97)
    delta_cm = delta_au * AU_CM
    rho_cm = delta_cm * math.radians(rho_arcsec / 3600.0)
    # Standard A'Hearn formula: Af*rho = (2 * r_h[au] * delta[cm])^2 / rho[cm] * (F_coma / F_sun)
    # wait: F_sun is at 1 au! So factor is (2 * r_h_au * delta_cm)^2 / rho_cm * 10^(-0.4*(m_coma - m_sun))
    return ((2.0 * r_h_au * delta_cm) ** 2 / rho_cm) * (10.0 ** (-0.4 * (m_coma - m_sun)))


def coma_flux_njy_from_afrho(afrho: float, filt: str, r_h_au: float, delta_au: float, rho_arcsec: float) -> float:
    """Inverse of afrho_cm: total flux in nJy of a 1/r coma within radius rho_arcsec."""
    if afrho <= 0:
        return 0.0
    m_sun = SOLAR_AB_MAG.get(filt.lower(), -26.97)
    delta_cm = delta_au * AU_CM
    rho_cm = delta_cm * math.radians(rho_arcsec / 3600.0)
    ratio = afrho * rho_cm / ((2.0 * r_h_au * delta_cm) ** 2)
    m_coma = m_sun - 2.5 * math.log10(ratio)
    return njy_from_abmag(m_coma)


# ---------------- Universal-variable Kepler propagation ----------------

def _stumpff(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    C = np.empty_like(z, dtype=float)
    S = np.empty_like(z, dtype=float)
    p = z > 1e-6
    n = z < -1e-6
    o = ~(p | n)
    if np.any(p):
        sz = np.sqrt(z[p])
        C[p] = (1.0 - np.cos(sz)) / z[p]
        S[p] = (sz - np.sin(sz)) / (sz ** 3)
    if np.any(n):
        sn = np.sqrt(-z[n])
        C[n] = (np.cosh(sn) - 1.0) / (-z[n])
        S[n] = (np.sinh(sn) - sn) / (sn ** 3)
    if np.any(o):
        C[o] = 0.5 - z[o] / 24.0 + (z[o] ** 2) / 720.0
        S[o] = 1.0 / 6.0 - z[o] / 120.0 + (z[o] ** 2) / 5040.0
    return C, S


def kepler_vec(r0: np.ndarray, v0: np.ndarray, dt: np.ndarray, mu: float = MU) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized universal-variable two-body Kepler propagator.
    r0, v0: (N, 3) in au, au/d; dt: scalar or (N,) in days.
    Returns r, v (N, 3) in au, au/d.
    """
    r0 = np.atleast_2d(np.asarray(r0, float))
    v0 = np.atleast_2d(np.asarray(v0, float))
    n = len(r0)
    dt = np.broadcast_to(np.asarray(dt, float), (n,)).copy()
    r0n = np.linalg.norm(r0, axis=1)
    vr0 = np.sum(r0 * v0, axis=1) / r0n
    v02 = np.sum(v0 * v0, axis=1)
    alpha = 2.0 / r0n - v02 / mu
    sm = math.sqrt(mu)

    # Initial guess for universal anomaly chi
    chi = np.where(
        alpha > 1e-9,
        sm * dt * alpha,
        np.where(
            alpha < -1e-9,
            np.sign(dt) * np.sqrt(-1.0 / np.where(alpha < -1e-9, alpha, -1.0))
            * np.log(
                np.maximum(
                    1.0001,
                    -2.0 * mu * alpha * dt
                    / (
                        vr0
                        + np.sign(dt)
                        * np.sqrt(-mu / np.where(alpha < -1e-9, alpha, -1.0))
                        * (1.0 - r0n * alpha)
                    ),
                )
            ),
            sm * dt / r0n,
        ),
    )
    # Fallback for near-parabolic or bad guesses
    bad = ~np.isfinite(chi) | (np.abs(chi) > 1e4)
    chi[bad] = sm * dt[bad] / r0n[bad]

    for _ in range(80):
        z = np.clip(alpha * chi * chi, -400.0, 400.0)
        C, S = _stumpff(z)
        F = r0n * vr0 / sm * chi * chi * C + (1.0 - alpha * r0n) * (chi ** 3) * S + r0n * chi - sm * dt
        dF = r0n * vr0 / sm * chi * (1.0 - z * S) + (1.0 - alpha * r0n) * chi * chi * C + r0n
        step = np.where(np.abs(dF) > 1e-15, F / dF, 0.0)
        step = np.clip(step, -5.0, 5.0)
        chi = chi - step
        if np.nanmax(np.abs(step)) < 1e-11:
            break

    z = np.clip(alpha * chi * chi, -400.0, 400.0)
    C, S = _stumpff(z)
    f = 1.0 - chi * chi / r0n * C
    g = dt - (chi ** 3) * S / sm
    r = f[:, None] * r0 + g[:, None] * v0
    rn = np.linalg.norm(r, axis=1)
    fd = sm / (rn * r0n) * (alpha * (chi ** 3) * S - chi)
    gd = 1.0 - chi * chi / rn * C
    v = fd[:, None] * r0 + gd[:, None] * v0
    return r, v


def ecl_to_eq_vec(v_ecl: np.ndarray) -> np.ndarray:
    v = np.asarray(v_ecl, float)
    out = np.empty_like(v)
    out[..., 0] = v[..., 0]
    out[..., 1] = COS_EPS * v[..., 1] - SIN_EPS * v[..., 2]
    out[..., 2] = SIN_EPS * v[..., 1] + COS_EPS * v[..., 2]
    return out


def elements_to_perihelion_state(q: np.ndarray, e: np.ndarray, inc_deg: np.ndarray, om_deg: np.ndarray, w_deg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized perihelion state (r0, v0) in equatorial ICRF (au, au/d) from ecliptic J2000 elements.
    om_deg = longitude of ascending node (Omega), w_deg = argument of perihelion (omega).
    """
    q = np.asarray(q, float)
    e = np.asarray(e, float)
    Om = np.radians(np.asarray(om_deg, float))
    inc = np.radians(np.asarray(inc_deg, float))
    w = np.radians(np.asarray(w_deg, float))

    cO, sO = np.cos(Om), np.sin(Om)
    ci, si = np.cos(inc), np.sin(inc)
    cw, sw = np.cos(w), np.sin(w)

    # Perifocal unit vectors P (toward perihelion) and Q (in orbit plane, +90 deg)
    Px = cO * cw - sO * sw * ci
    Py = sO * cw + cO * sw * ci
    Pz = sw * si

    Qx = -cO * sw - sO * cw * ci
    Qy = -sO * sw + cO * cw * ci
    Qz = cw * si

    p = q * (1.0 + e)
    v_peri = np.sqrt(MU * p) / q

    r_ecl = np.stack([q * Px, q * Py, q * Pz], axis=-1)
    v_ecl = np.stack([v_peri * Qx, v_peri * Qy, v_peri * Qz], axis=-1)
    return ecl_to_eq_vec(r_ecl), ecl_to_eq_vec(v_ecl)


def asteroid_elements_to_state(a: np.ndarray, e: np.ndarray, inc_deg: np.ndarray, om_deg: np.ndarray, w_deg: np.ndarray, ma_deg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized elliptic orbital elements (a, e, inc, Omega, omega, M) at epoch -> equatorial ICRF (r0, v0)."""
    a = np.asarray(a, float)
    e = np.asarray(e, float)
    M = np.radians(np.asarray(ma_deg, float)) % (2.0 * np.pi)
    E = M + e * np.sin(M)
    for _ in range(25):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E = E - dE
        if np.nanmax(np.abs(dE)) < 1e-12:
            break
    cE, sE = np.cos(E), np.sin(E)
    sq = np.sqrt(np.maximum(0.0, 1.0 - e * e))
    x_pf = a * (cE - e)
    y_pf = a * sq * sE
    n_mean = np.sqrt(MU / (a ** 3))
    r_mag = a * (1.0 - e * cE)
    vx_pf = -n_mean * a * a / r_mag * sE
    vy_pf = n_mean * a * a / r_mag * sq * cE

    Om = np.radians(np.asarray(om_deg, float))
    inc = np.radians(np.asarray(inc_deg, float))
    w = np.radians(np.asarray(w_deg, float))
    cO, sO = np.cos(Om), np.sin(Om)
    ci, si = np.cos(inc), np.sin(inc)
    cw, sw = np.cos(w), np.sin(w)

    Px = cO * cw - sO * sw * ci
    Py = sO * cw + cO * sw * ci
    Pz = sw * si
    Qx = -cO * sw - sO * cw * ci
    Qy = -sO * sw + cO * cw * ci
    Qz = cw * si

    r_ecl = np.stack([x_pf * Px + y_pf * Qx, x_pf * Py + y_pf * Qy, x_pf * Pz + y_pf * Qz], axis=-1)
    v_ecl = np.stack([vx_pf * Px + vy_pf * Qx, vx_pf * Py + vy_pf * Qy, vx_pf * Pz + vy_pf * Qz], axis=-1)
    return ecl_to_eq_vec(r_ecl), ecl_to_eq_vec(v_ecl)


# ---------------- Sun / Earth / Roman L2 observer states ----------------

def get_sun_bary_km(mjd_utc: float) -> tuple[np.ndarray, np.ndarray]:
    """Barycentric ICRF state of the Sun (km, km/s) at mjd_utc, cached per 0.02 d."""
    cache = _load_json(_SUN_CACHE_PATH)
    key = f"sun|{round(mjd_utc * 50) / 50:.2f}"
    if key not in cache:
        t0 = Time(round(mjd_utc * 50) / 50, format="mjd", scale="utc")
        try:
            r = requests.get(
                "https://ssd.jpl.nasa.gov/api/horizons.api",
                params=dict(
                    format="text",
                    COMMAND="'10'",
                    OBJ_DATA="NO",
                    MAKE_EPHEM="YES",
                    EPHEM_TYPE="VECTORS",
                    CENTER="'500@0'",
                    TLIST=f"'{t0.tdb.jd:.9f}'",
                    REF_PLANE="FRAME",
                    REF_SYSTEM="ICRF",
                    VEC_TABLE="2",
                    OUT_UNITS="KM-S",
                    CSV_FORMAT="YES",
                ),
                headers=UA_HEADERS,
                timeout=60,
            )
            r.raise_for_status()
            s = r.text
            vals = [float(x) for x in s[s.index("$$SOE") + 5 : s.index("$$EOE")].strip().split(",")[2:8]]
            cache[key] = {"r": vals[:3], "v": vals[3:], "src": "horizons"}
        except Exception:
            p, v = get_body_barycentric_posvel("sun", t0)
            cache[key] = {"r": list(p.xyz.to_value("km")), "v": list(v.xyz.to_value("km/s")), "src": "astropy"}
        _save_json(_SUN_CACHE_PATH, cache)
    c = cache[key]
    dt_s = (mjd_utc - float(key.split("|")[1])) * 86400.0
    return np.array(c["r"]) + np.array(c["v"]) * dt_s, np.array(c["v"])


def get_daily_roman_approx_table(mjd_start: int = 61296, mjd_end: int = 61386) -> tuple[np.ndarray, np.ndarray]:
    """Heliocentric equatorial approx Roman L2 positions (au) for integer MJDs using Earth + 0.0100 au anti-sunward."""
    mjds = np.arange(mjd_start, mjd_end + 1, dtype=float)
    cache_p = WORK_DIR / "cache_daily_roman_l2.npz"
    if cache_p.exists():
        z = np.load(cache_p)
        if len(z["mjds"]) == len(mjds) and z["mjds"][0] == mjds[0]:
            return z["mjds"], z["R_l2"]
    R_l2 = np.zeros((len(mjds), 3), dtype=float)
    for i, m in enumerate(mjds):
        t = Time(m, format="mjd", scale="utc")
        pe, _ = get_body_barycentric_posvel("earth", t)
        ps, _ = get_body_barycentric_posvel("sun", t)
        re = (pe.xyz - ps.xyz).to_value("au")
        re_hat = re / np.linalg.norm(re)
        R_l2[i] = re + 0.0100 * re_hat
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache_p, mjds=mjds, R_l2=R_l2)
    return mjds, R_l2


def roman_helio_from_wcs(wcs_path: pathlib.Path) -> dict[str, Any]:
    """Extract exact mid-exposure time, exptime, filter, detector, s_region polygon,
    and Roman heliocentric state (R_au, V_au_d) from an L2 _wcs.asdf file.
    """
    with asdf.open(str(wcs_path)) as af:
        m = af["roman"]["meta"]
        exp_m = m["exposure"]
        eph = m["ephemeris"]
        t0 = Time(str(exp_m["start_time"]), scale="utc")
        t1 = Time(str(exp_m["end_time"]), scale="utc")
        t_mid = t0 + (t1 - t0) / 2.0
        exptime = float(exp_m.get("exposure_time", (t1 - t0).to_value("s")))
        t_eph = Time(float(eph["time"]), format="mjd", scale="utc")
        rb = np.array([float(eph["spatial_x"]), float(eph["spatial_y"]), float(eph["spatial_z"])])
        vb = np.array([float(eph["velocity_x"]), float(eph["velocity_y"]), float(eph["velocity_z"])])
        dt_s = (t_mid - t_eph).to_value("s")
        rs, vs = get_sun_bary_km(t_mid.mjd)
        R_au = (rb + vb * dt_s - rs) / AU_KM
        V_aud = (vb - vs) * 86400.0 / AU_KM
        s_reg = str(m["wcsinfo"]["s_region"])
        ra_ref = float(m["wcsinfo"]["ra_ref"])
        dec_ref = float(m["wcsinfo"]["dec_ref"])
        filt = str(m["instrument"]["optical_element"]).lower()
        det = str(m["instrument"]["detector"]).lower()
    return {
        "mjd_mid": float(t_mid.mjd),
        "t_mid_iso": t_mid.isot,
        "mjd_tdb": float(t_mid.tdb.mjd),
        "exptime": exptime,
        "R_au": R_au,
        "V_aud": V_aud,
        "s_region": s_reg,
        "ra_ref": ra_ref,
        "dec_ref": dec_ref,
        "filt": filt,
        "det": det,
    }


def parse_sregion_poly(s_region: str) -> np.ndarray:
    toks = str(s_region).replace("POLYGON", "").replace("ICRS", "").split()
    return np.array([float(x) for x in toks], dtype=float).reshape(-1, 2)


def point_in_sregion(ra_deg: float, dec_deg: float, s_region: str, margin_arcsec: float = 0.0) -> bool:
    poly_rd = parse_sregion_poly(s_region)
    ra0, dec0 = float(poly_rd[:, 0].mean()), float(poly_rd[:, 1].mean())
    # Tangent-plane projection in arcsec
    def _proj(ra, dec):
        a = np.radians(ra)
        d = np.radians(dec)
        a0, d0 = math.radians(ra0), math.radians(dec0)
        c = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
        xi = np.cos(d) * np.sin(a - a0) / c
        eta = (math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / c
        return np.degrees(xi) * 3600.0, np.degrees(eta) * 3600.0

    px, py = _proj(poly_rd[:, 0], poly_rd[:, 1])
    poly = np.column_stack([px, py])
    qx, qy = _proj(ra_deg, dec_deg)
    cx, cy = poly.mean(axis=0)
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]])
        nn = np.hypot(n[0], n[1])
        if nn == 0:
            continue
        n /= nn
        if np.dot(np.array([cx, cy]) - a, n) < 0:
            n = -n
        if (qx - a[0]) * n[0] + (qy - a[1]) * n[1] < margin_arcsec:
            return False
    return True


def horizons_sun_state(desig: str, mjd_tdb: float) -> tuple[np.ndarray, np.ndarray] | None:
    """Query JPL Horizons for Sun-centered ICRF state (r_au, v_au_d) at mjd_tdb (cached)."""
    cache = _load_json(_HORIZONS_CACHE_PATH)
    key = f"{desig}|{mjd_tdb:.4f}"
    if key in cache:
        v = cache[key]
        return (np.array(v["r"]), np.array(v["v"])) if v is not None else None
    jd_tdb = mjd_tdb + 2400000.5
    # Try multiple command formats for comets / asteroids
    cmds = [f"'{desig}'", f"'DES={desig};'"]
    for cmd in cmds:
        try:
            r = requests.get(
                "https://ssd.jpl.nasa.gov/api/horizons.api",
                params=dict(
                    format="text",
                    COMMAND=cmd,
                    OBJ_DATA="NO",
                    MAKE_EPHEM="YES",
                    EPHEM_TYPE="VECTORS",
                    CENTER="'500@10'",
                    TLIST=f"'{jd_tdb:.8f}'",
                    REF_PLANE="FRAME",
                    REF_SYSTEM="ICRF",
                    VEC_TABLE="2",
                    OUT_UNITS="AU-D",
                    CSV_FORMAT="YES",
                ),
                headers=UA_HEADERS,
                timeout=45,
            )
            r.raise_for_status()
            txt = r.text
            if "$$SOE" in txt and "$$EOE" in txt:
                line = txt[txt.index("$$SOE") + 5 : txt.index("$$EOE")].strip().splitlines()[0]
                parts = line.split(",")
                rv = [float(x) for x in parts[2:8]]
                cache[key] = {"r": rv[:3], "v": rv[3:]}
                _save_json(_HORIZONS_CACHE_PATH, cache)
                return np.array(rv[:3]), np.array(rv[3:])
        except Exception:
            continue
    cache[key] = None
    _save_json(_HORIZONS_CACHE_PATH, cache)
    return None


def apparent_from_state(r_helio: np.ndarray, v_helio: np.ndarray, t_state_tdb: float, t_obs_tdb: float, R_obs: np.ndarray, V_obs: np.ndarray) -> dict[str, float]:
    """Light-time-corrected apparent RA, Dec, sky-plane rates (arcsec/hr), anti-solar PA, motion PA, r_h, delta, elongation."""
    r0 = np.atleast_2d(r_helio)
    v0 = np.atleast_2d(v_helio)
    lt = 0.0
    r = r0
    v = v0
    for _ in range(4):
        r, v = kepler_vec(r0, v0, np.array([(t_obs_tdb - lt) - t_state_tdb]))
        dvec = r[0] - R_obs
        delta = float(np.linalg.norm(dvec))
        lt = delta / CLIGHT
    u = dvec / delta
    ra = float(math.degrees(math.atan2(u[1], u[0])) % 360.0)
    dec = float(math.degrees(math.asin(max(-1.0, min(1.0, u[2])))))
    a_r, d_r = math.radians(ra), math.radians(dec)
    e_hat = np.array([-math.sin(a_r), math.cos(a_r), 0.0])
    n_hat = np.array([-math.sin(d_r) * math.cos(a_r), -math.sin(d_r) * math.sin(a_r), math.cos(d_r)])

    rel = v[0] - V_obs
    rdot = float(np.dot(rel, u))
    perp = (rel - rdot * u) / delta
    rate_e = float(np.dot(perp, e_hat) * RATE_AS_HR)
    rate_n = float(np.dot(perp, n_hat) * RATE_AS_HR)
    pa_motion = float(math.degrees(math.atan2(rate_e, rate_n)) % 360.0)

    r_h = float(np.linalg.norm(r[0]))
    r_hat = r[0] / r_h  # Sun -> body (anti-solar direction at the body)
    # Project anti-solar direction onto sky plane at body
    anti_e = float(np.dot(r_hat, e_hat))
    anti_n = float(np.dot(r_hat, n_hat))
    pa_antisolar = float(math.degrees(math.atan2(anti_e, anti_n)) % 360.0)

    sun_dir = -R_obs / np.linalg.norm(R_obs)
    elong = float(math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u, sun_dir)))))))
    phase = float(math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(r_hat, u)))))))

    return {
        "ra": ra,
        "dec": dec,
        "rate_e": rate_e,
        "rate_n": rate_n,
        "rate_tot": float(math.hypot(rate_e, rate_n)),
        "pa_motion": pa_motion,
        "pa_antisolar": pa_antisolar,
        "r_h_au": r_h,
        "delta_au": delta,
        "elong_deg": elong,
        "phase_deg": phase,
    }


def sb_ident_roman(ra: float, dec: float, mjd_utc: float, hw_deg: float, R_au: np.ndarray, V_aud: np.ndarray, cache_path: pathlib.Path) -> pd.DataFrame | None:
    """Query JPL sb_ident.api (two-pass) at Roman's exact heliocentric state (R_au, V_aud)."""
    from astropy.coordinates import SkyCoord
    import astropy.units as u

    def _hms(r_d):
        h = (r_d % 360.0) / 15.0 + 1e-9
        return f"{int(h):02d}-{int(h * 60) % 60:02d}-{(h * 3600) % 60:05.2f}"

    def _dms(d_d):
        s = "M" if d_d < 0 else ""
        d_d = abs(d_d) + 1e-9
        return s + f"{int(d_d):02d}-{int(d_d * 60) % 60:02d}-{(d_d * 3600) % 60:04.1f}"

    if cache_path.exists():
        js = json.loads(cache_path.read_text(encoding="utf-8"))
    else:
        t = Time(mjd_utc, format="mjd", scale="utc")
        params = {
            "obs-time": t.strftime("%Y-%m-%d_%H:%M:%S"),
            "fov-ra-center": _hms(ra),
            "fov-dec-center": _dms(dec),
            "fov-ra-hwidth": f"{hw_deg:.3f}",
            "fov-dec-hwidth": f"{hw_deg:.3f}",
            "two-pass": "true",
            "suppress-first-pass": "true",
            "mag-required": "false",
            "xobs-hel": ",".join(f"{x:.12E}" for x in list(R_au) + list(V_aud)),
        }
        js = None
        for attempt in range(3):
            try:
                r = requests.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=params, headers=UA_HEADERS, timeout=(30, 300))
                r.raise_for_status()
                js = r.json()
                break
            except Exception as exc:
                print(f"  [sb_ident] attempt {attempt+1} failed: {exc}", flush=True)
                time.sleep(8 * (attempt + 1))
        if js is None:
            return None
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(js), encoding="utf-8")

    rows = []
    def fparse(s):
        if s in ("n.a.", "", None):
            return np.nan
        try:
            return float(str(s).strip().rstrip("TNtn*"))
        except Exception:
            return np.nan
    for o in js.get("data_second_pass") or []:
        c = SkyCoord(o[1], o[2].replace("'", " ").replace('"', ""), unit=(u.hourangle, u.deg))
        rows.append({
            "name": str(o[0]).strip(),
            "ra": float(c.ra.deg),
            "dec": float(c.dec.deg),
            "V": fparse(o[6]) if len(o) > 6 else np.nan,
            "ra_rate": fparse(o[7]) if len(o) > 7 else np.nan,
            "dec_rate": fparse(o[8]) if len(o) > 8 else np.nan,
        })
    return pd.DataFrame(rows, columns=["name", "ra", "dec", "V", "ra_rate", "dec_rate"])


# Self-check unit tests on import
assert abs(ang_sep_arcsec(10.0, 0.0, 10.0, 1.0) - 3600.0) < 1e-4
assert abs(afrho_cm(coma_flux_njy_from_afrho(25.0, "f146", 2.5, 2.0, 1.5), "f146", 2.5, 2.0, 1.5) - 25.0) < 1e-6
