#!/usr/bin/env python3
"""Shared physics, WFI 18-detector geometry, load-gating, and HTTP range-cutout library
for the All-73-Field Roman x Gaia DR4 Dormant Black Hole & Dark Compact-Remnant Search.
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

import csv
import io
import json
import math
import pathlib
import re
import struct
import time
from typing import Any

import numpy as np
import requests

HERE = pathlib.Path(__file__).resolve().parent
MODULE_ROOT = HERE.parent
WORK_DIR = MODULE_ROOT / "work"
SKYDEX_DIR = MODULE_ROOT / "skydex"
PROJECT_ROOT = MODULE_ROOT.parent.parent

ROMAN_BUCKET = "https://stpubdata.s3.amazonaws.com/"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GENERIC_UA = "roman-agy-research/1.0"
ARCSEC_PER_DEG = 3600.0
IMAGING_FILTERS = ("f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213")

# Pecaut & Mamajek (2013, updated 2022.04.16) solar-metallicity dwarf sequence: Mass (Msun) -> M_G (mag), M_Ks (Vega), Teff (K), R (Rsun)
PM_MASS = np.array([0.080, 0.085, 0.10, 0.14, 0.18, 0.23, 0.30, 0.38, 0.45, 0.52, 0.60, 0.70, 0.80, 0.90, 1.00, 1.15, 1.30, 1.50, 1.75, 2.00, 2.50])
PM_MG = np.array([16.60, 16.00, 14.50, 13.00, 12.10, 11.40, 10.65, 9.90, 9.25, 8.65, 7.95, 7.05, 6.20, 5.35, 4.65, 3.80, 3.10, 2.35, 1.65, 1.10, 0.25])
PM_TEFF = np.array([2350, 2450, 2700, 3000, 3180, 3320, 3450, 3580, 3720, 3890, 4150, 4480, 4920, 5380, 5770, 6150, 6550, 7100, 7850, 8600, 10000], dtype=float)
PM_RAD = np.array([0.102, 0.108, 0.125, 0.168, 0.208, 0.255, 0.315, 0.385, 0.445, 0.505, 0.580, 0.675, 0.765, 0.865, 1.000, 1.160, 1.340, 1.580, 1.850, 2.150, 2.600], dtype=float)


def get_loadavg_1m() -> float:
    with open("/proc/loadavg", "r", encoding="utf-8") as fh:
        return float(fh.read().split()[0])


def wait_for_load_gate(max_load: float = 25.5, poll_s: float = 15.0, label: str = "bh_remnants") -> float:
    while True:
        ld = get_loadavg_1m()
        if ld < max_load:
            return ld
        print(f"[load-gate:{label}] load1m={ld:.2f} >= {max_load:.2f}; waiting {poll_s:.0f}s...", flush=True)
        time.sleep(poll_s)


def ang_sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> Any:
    a1 = np.radians(np.asarray(ra1, float))
    d1 = np.radians(np.asarray(dec1, float))
    a2 = np.radians(np.asarray(ra2, float))
    d2 = np.radians(np.asarray(dec2, float))
    s = np.sin((d2 - d1) * 0.5) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) * 0.5) ** 2
    return np.degrees(2.0 * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))) * ARCSEC_PER_DEG


assert abs(float(ang_sep_arcsec(10.0, 0.0, 10.0, 1.0)) - 3600.0) < 1e-4, "Unit test failed on ang_sep_arcsec"


def tan_project(ra: Any, dec: Any, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    """Gnomonic tangent-plane projection -> (xi_east_arcsec, eta_north_arcsec)."""
    a = np.radians(np.asarray(ra, float))
    d = np.radians(np.asarray(dec, float))
    a0 = math.radians(float(ra0))
    d0 = math.radians(float(dec0))
    c = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    c = np.where(np.abs(c) < 1e-12, 1e-12, c)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / c) * ARCSEC_PER_DEG
    eta = np.degrees((math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / c) * ARCSEC_PER_DEG
    return xi, eta


def tan_deproject(xi: Any, eta: Any, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    x = np.radians(np.asarray(xi, float) / ARCSEC_PER_DEG)
    e = np.radians(np.asarray(eta, float) / ARCSEC_PER_DEG)
    a0 = math.radians(float(ra0))
    d0 = math.radians(float(dec0))
    den = math.cos(d0) - e * math.sin(d0)
    ra = a0 + np.arctan2(x, den)
    dec = np.arctan2((math.sin(d0) + e * math.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360.0, np.degrees(dec)


def to_uv(ra: Any, dec: Any, ra_ref: float, dec_ref: float, roll_ref: float) -> tuple[np.ndarray, np.ndarray]:
    xi, eta = tan_project(ra, dec, ra_ref, dec_ref)
    th = math.radians(float(roll_ref))
    c, s = math.cos(th), math.sin(th)
    return xi * c - eta * s, xi * s + eta * c


def det_polys(ra_ref: float, dec_ref: float, roll_ref: float, geom: dict[int, np.ndarray]) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    th = math.radians(float(roll_ref))
    c, s = math.cos(th), math.sin(th)
    out = {}
    for d, uv in geom.items():
        xi = uv[:, 0] * c + uv[:, 1] * s
        eta = -uv[:, 0] * s + uv[:, 1] * c
        out[d] = tan_deproject(xi, eta, ra_ref, dec_ref)
    return out


def inside_poly(u: Any, v: Any, poly: np.ndarray, margin: float = 0.0) -> np.ndarray:
    """Points inside convex quadrilateral poly (4x2 in arcsec) by >= margin arcsec."""
    cen = poly.mean(axis=0)
    ok = np.ones(np.shape(u), dtype=bool)
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]], dtype=float)
        n /= max(float(np.hypot(n[0], n[1])), 1e-12)
        if float(np.dot(cen - a, n)) < 0.0:
            n = -n
        ok &= ((u - a[0]) * n[0] + (v - a[1]) * n[1]) >= margin
    return ok


def icrs_to_gal(ra_deg: Any, dec_deg: Any) -> tuple[np.ndarray, np.ndarray]:
    """Exact IAU 1958 / Hipparcos J2000 ICRS -> Galactic (l, b) in degrees."""
    a = np.radians(np.asarray(ra_deg, float))
    d = np.radians(np.asarray(dec_deg, float))
    x = np.cos(d) * np.cos(a)
    y = np.cos(d) * np.sin(a)
    z = np.sin(d)
    R = np.array([
        [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
        [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
        [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
    ])
    gx = R[0, 0] * x + R[0, 1] * y + R[0, 2] * z
    gy = R[1, 0] * x + R[1, 1] * y + R[1, 2] * z
    gz = R[2, 0] * x + R[2, 1] * y + R[2, 2] * z
    b = np.degrees(np.arcsin(np.clip(gz, -1.0, 1.0)))
    l = np.degrees(np.arctan2(gy, gx)) % 360.0
    return l, b


def gal_to_icrs(l_deg: Any, b_deg: Any) -> tuple[np.ndarray, np.ndarray]:
    l = np.radians(np.asarray(l_deg, float))
    b = np.radians(np.asarray(b_deg, float))
    gx = np.cos(b) * np.cos(l)
    gy = np.cos(b) * np.sin(l)
    gz = np.sin(b)
    R_T = np.array([
        [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
        [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
        [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
    ]).T
    x = R_T[0, 0] * gx + R_T[0, 1] * gy + R_T[0, 2] * gz
    y = R_T[1, 0] * gx + R_T[1, 1] * gy + R_T[1, 2] * gz
    z = R_T[2, 0] * gx + R_T[2, 1] * gy + R_T[2, 2] * gz
    dec = np.degrees(np.arcsin(np.clip(z, -1.0, 1.0)))
    ra = np.degrees(np.arctan2(y, x)) % 360.0
    return ra, dec


def tap_adql_csv(adql: str, tap_url: str = GAIA_TAP, timeout: int = 60, retries: int = 4) -> list[dict[str, str]]:
    hdrs = {"User-Agent": GENERIC_UA, "Accept": "text/csv, text/plain, */*"}
    last_err = None
    for att in range(1, retries + 1):
        try:
            r = requests.post(
                tap_url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                headers=hdrs,
                timeout=timeout,
            )
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:250]}")
            txt = r.text.strip()
            if txt.startswith("<?xml") or "<VOTABLE" in txt[:300]:
                raise RuntimeError(f"TAP XML error: {txt[:300]}")
            lines = [ln for ln in txt.splitlines() if ln.strip() and not ln.startswith("#")]
            if not lines:
                return []
            return list(csv.DictReader(io.StringIO("\n".join(lines))))
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * att)
    raise RuntimeError(f"TAP ADQL failed after {retries} retries: {last_err}")


def ti_to_campbell(A: float, B: float, F: float, G: float) -> tuple[float, float, float, float]:
    """Convert Thiele-Innes elements (A, B, F, G in mas) to Campbell (a0_mas, inc_deg, omega_deg, Omega_deg)."""
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a0 = math.sqrt(max(0.0, u + math.sqrt(max(0.0, u * u - v * v))))
    if a0 <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    inc = math.degrees(math.acos(max(-1.0, min(1.0, v / (a0 * a0)))))
    wpW = math.atan2(B - F, A + G)
    wmW = math.atan2(-B - F, A - G)
    w = 0.5 * (wpW + wmW)
    W = 0.5 * (wpW - wmW)
    if W < 0.0:
        W += math.pi
        w += math.pi
    return a0, inc, math.degrees(w % (2.0 * math.pi)), math.degrees(W % (2.0 * math.pi))


_SHAHAF_QS = np.linspace(0.01, 2.50, 500)
_SHAHAF_TERM1 = _SHAHAF_QS / ((1.0 + _SHAHAF_QS) ** (2.0 / 3.0))
_SHAHAF_1PQ13 = (1.0 + _SHAHAF_QS) ** (1.0 / 3.0)
_SHAHAF_M1 = _SHAHAF_QS <= 1.05
_SHAHAF_M2 = _SHAHAF_QS <= 2.10


def solve_dark_companion_m2(a0_mas: float, plx_mas: float, period_d: float, m1_msun: float) -> tuple[float, float, float]:
    """Given photocenter semi-major axis a0_mas, parallax plx_mas, period_d, and primary mass m1_msun,
    compute dark-companion M2 (Msun), Shahaf+2019 AMRF, and astrometric mass function f(M) (Msun).
    Starts strictly above the unique positive root (m2_0 = fm + (fm*m1^2)^(1/3) + sqrt(2*fm*m1)),
    where g(m2) = m2^3 - fm*(m1+m2)^2 is strictly positive and strictly convex (g'>0, g''>0).
    """
    if plx_mas <= 0.0 or a0_mas <= 0.0 or period_d <= 0.0 or m1_msun <= 0.0:
        return math.nan, math.nan, math.nan
    a0_au = a0_mas / plx_mas
    p_yr = period_d / 365.25
    amrf = a0_au * (m1_msun ** (-1.0 / 3.0)) * (p_yr ** (-2.0 / 3.0))
    f_m = (a0_au ** 3) / (p_yr ** 2)
    m2 = f_m + ((f_m * m1_msun * m1_msun) ** (1.0 / 3.0)) + math.sqrt(2.0 * f_m * m1_msun)
    for _ in range(12):
        fv = m2 * m2 * m2 - f_m * (m1_msun + m2) * (m1_msun + m2)
        fp = 3.0 * m2 * m2 - 2.0 * f_m * (m1_msun + m2)
        dm = fv / fp
        m2 -= dm
        if abs(dm) <= 1e-12 * m2:
            break
    return m2, amrf, f_m


def shahaf_ceilings(m1_msun: float, mg1_obs: float | None = None) -> tuple[float, float]:
    """Compute Shahaf+2019 Class I (single MS companion) and Class II (equal-mass MS+MS inner binary)
    maximum AMRF ceilings for primary mass m1_msun (and optional observed dereddened M_G0).
    """
    m1 = max(0.08, min(2.5, float(m1_msun)))
    mg1 = float(mg1_obs) if (mg1_obs is not None and math.isfinite(mg1_obs)) else float(np.interp(m1, PM_MASS, PM_MG))
    # Class I: single MS star of mass q * m1
    mg2_s = np.interp(_SHAHAF_QS * m1, PM_MASS, PM_MG, left=20.0, right=-2.0)
    s1 = 10.0 ** (-0.4 * (mg2_s - mg1))
    amrf_1 = np.abs(_SHAHAF_TERM1 - (s1 / (1.0 + s1)) * _SHAHAF_1PQ13)
    c1_max = float(np.max(amrf_1[_SHAHAF_M1]))

    # Class II: equal-mass MS+MS inner binary of total mass q * m1 (each star 0.5 * q * m1)
    mg_each = np.interp((0.5 * m1) * _SHAHAF_QS, PM_MASS, PM_MG, left=20.0, right=-2.0)
    s2 = 2.0 * (10.0 ** (-0.4 * (mg_each - mg1)))
    amrf_2 = np.abs(_SHAHAF_TERM1 - (s2 / (1.0 + s2)) * _SHAHAF_1PQ13)
    c2_max = float(np.max(amrf_2[_SHAHAF_M2]))
    return c1_max, c2_max
