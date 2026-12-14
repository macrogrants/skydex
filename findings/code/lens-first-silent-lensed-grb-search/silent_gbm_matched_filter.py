#!/usr/bin/env python3
"""Continuous Fermi-GBM 50-300 keV matched-filter & 12-detector forensic vetter.

Streams daily POSHIST + 12-NaI CTIME telemetry directly from NASA HEASARC AWS S3
Open Data and runs sky-projected matched filtering for untriggered lensed GRB
echoes. Default invocation reproduces the blind Rank #1 recovery of GRB 251214B
using the GRB 251115A template on continuous 2025-12-14 data (~12 s runtime).

Usage:
  uv run --with numpy --with astropy --with requests \
      python3 findings/code/lens-first-silent-lensed-grb-search/silent_gbm_matched_filter.py
"""

from __future__ import annotations

import argparse
import io
import math
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from astropy.io import fits
from astropy.time import Time, TimeDelta

S3 = "https://nasa-heasarc.s3.amazonaws.com/fermi/data/gbm"
NAI_NAMES = ["n0", "n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9", "na", "nb"]
NAI_AZ_ZEN = [
    (45.89, 20.58), (45.11, 45.31), (58.44, 90.21), (314.87, 45.24),
    (303.15, 90.27), (3.35, 89.79), (224.93, 20.43), (224.62, 46.18),
    (236.61, 89.97), (135.19, 45.55), (123.73, 90.42), (183.74, 90.32),
]
NAI_NORMALS = np.array([
    [math.sin(math.radians(z)) * math.cos(math.radians(a)),
     math.sin(math.radians(z)) * math.sin(math.radians(a)),
     math.cos(math.radians(z))]
    for a, z in NAI_AZ_ZEN
], dtype=np.float64)
FERMI_EPOCH_TT = Time("2001-01-01T00:00:00", format="isot", scale="utc").tt
EARTH_R_KM = 6371.0


def mjd_utc_to_met(mjd_utc: float) -> float:
    return float((Time(mjd_utc, format="mjd", scale="utc").tt - FERMI_EPOCH_TT).sec)


def met_to_utc_iso(met: float) -> str:
    return (FERMI_EPOCH_TT + TimeDelta(met, format="sec")).utc.iso


def radec_to_vec(ra_deg: float, dec_deg: float) -> np.ndarray:
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])


def quat_to_sc_vec(q1, q2, q3, q4, v_j2000: np.ndarray) -> np.ndarray:
    qx, qy, qz, qw = -q1, -q2, -q3, q4
    vx, vy, vz = v_j2000
    tx = 2.0 * (qy * vz - qz * vy)
    ty = 2.0 * (qz * vx - qx * vz)
    tz = 2.0 * (qx * vy - qy * vx)
    return np.column_stack([
        vx + qw * tx + (qy * tz - qz * ty),
        vy + qw * ty + (qz * tx - qx * tz),
        vz + qw * tz + (qx * ty - qy * tx),
    ])


def fetch_s3_daily(yymmdd: str, kind: str, det: str = "all") -> bytes | None:
    yy, mm, dd = yymmdd[:2], yymmdd[2:4], yymmdd[4:6]
    ext = "fit" if kind == "poshist" else "pha"
    for ver in ("v00", "v01", "v02"):
        url = f"{S3}/daily/20{yy}/{mm}/{dd}/current/glg_{kind}_{det}_{yymmdd}_{ver}.{ext}"
        for _ in range(3):
            try:
                r = requests.get(url, timeout=25)
                if r.status_code == 200:
                    return r.content
                if r.status_code == 404:
                    break
            except Exception:
                time.sleep(0.3)
    return None


def parse_poshist(raw: bytes, ra_deg: float, dec_deg: float):
    with fits.open(io.BytesIO(raw)) as hdul:
        d = hdul[1].data
        met = np.asarray(d["SCLK_UTC"], dtype=np.float64)
        q1, q2, q3, q4 = [np.asarray(d[f"QSJ_{k}"], dtype=np.float64) for k in (1, 2, 3, 4)]
        px, py, pz = [np.asarray(d[f"POS_{k}"], dtype=np.float64) / 1000.0 for k in ("X", "Y", "Z")]
        flags = np.asarray(d["FLAGS"], dtype=np.int32)
    v_src = radec_to_vec(ra_deg, dec_deg)
    r_sc = np.sqrt(px * px + py * py + pz * pz)
    cos_earth = -(px * v_src[0] + py * v_src[1] + pz * v_src[2]) / np.maximum(r_sc, 1.0)
    limb_cos = np.sqrt(np.maximum(0.0, 1.0 - (EARTH_R_KM / np.maximum(r_sc, EARTH_R_KM + 1.0)) ** 2))
    in_saa = (flags & 2) != 0
    unocc = (cos_earth < (limb_cos - 0.02)) & (~in_saa)
    cos_det = quat_to_sc_vec(q1, q2, q3, q4, v_src) @ NAI_NORMALS.T
    return met, unocc, cos_det, in_saa


def parse_ctime_256ms(raw: bytes, t_start: float, n_bins: int, ch_lo: int = 3, ch_hi: int = 5):
    dt = 0.256
    with fits.open(io.BytesIO(raw)) as hdul:
        d = hdul["SPECTRUM"].data
        t = np.asarray(d["TIME"], dtype=np.float64)
        exp = np.asarray(d["EXPOSURE"], dtype=np.float64)
        cnt = np.asarray(d["COUNTS"], dtype=np.float64)
    good = (exp > 0.01) & (exp < 1.0)
    idx = np.floor((t[good] - t_start) / dt).astype(np.int64)
    in_b = (idx >= 0) & (idx < n_bins)
    idx = idx[in_b]
    c_band = np.sum(cnt[good][in_b, ch_lo:ch_hi + 1], axis=1)
    exp_g = exp[good][in_b]
    rate_sum = np.zeros(n_bins)
    exp_sum = np.zeros(n_bins)
    np.add.at(rate_sum, idx, c_band)
    np.add.at(exp_sum, idx, exp_g)
    valid = exp_sum >= 0.15
    return np.where(valid, rate_sum * (dt / np.maximum(exp_sum, 1e-6)), 0.0), valid


def detrend_pearson(x: np.ndarray, tmpl: np.ndarray) -> float:
    n = len(x)
    t_idx = np.arange(n, dtype=np.float64)
    A = np.column_stack([np.ones(n), t_idx])
    xd = x - A @ np.linalg.lstsq(A, x, rcond=None)[0]
    td = tmpl - tmpl.mean()
    denom = float(np.sqrt(np.sum(xd * xd) * np.sum(td * td)))
    return float(np.sum(xd * td) / denom) if denom > 1e-9 else 0.0


def run_blind_day_search(
    tmpl_day: str, tmpl_mjd: float, scan_day: str, ra_deg: float, dec_deg: float,
    t_pre: float = -1.5, t_post: float = 12.0, ch_lo: int = 3, ch_hi: int = 5,
) -> dict:
    t0_met = mjd_utc_to_met(tmpl_mjd)
    pos_t = fetch_s3_daily(tmpl_day, "poshist", "all")
    met_t, _, cos_t, _ = parse_poshist(pos_t, ra_deg, dec_deg)
    k0 = int(np.argmin(np.abs(met_t - t0_met)))
    ang = np.degrees(np.arccos(np.clip(cos_t[k0], -1, 1)))
    lit = sorted([i for i in range(12) if ang[i] < 60.0], key=lambda i: ang[i])[:4]
    t_g0 = t0_met - 80.0
    nb_t = int(round((160.0 + t_post) / 0.256))
    with ThreadPoolExecutor(max_workers=4) as pool:
        raws_t = list(pool.map(lambda i: fetch_s3_daily(tmpl_day, "ctime", NAI_NAMES[i]), lit))
    tot = sum(parse_ctime_256ms(r, t_g0, nb_t, ch_lo, ch_hi)[0] for r in raws_t)
    t_rel = (np.arange(nb_t) + 0.5) * 0.256 + t_g0 - t0_met
    bkg_m = ((t_rel >= -60.0) & (t_rel <= -8.0)) | ((t_rel >= t_post + 15.0) & (t_rel <= t_post + 65.0))
    tmpl = np.maximum(tot[(t_rel >= t_pre) & (t_rel <= t_post)] - float(np.median(tot[bkg_m])), 0.0)
    L = len(tmpl)

    pos_s = fetch_s3_daily(scan_day, "poshist", "all")
    met, unocc, cos_det, in_saa = parse_poshist(pos_s, ra_deg, dec_deg)
    dt = 0.256
    t_day0 = float(met[0])
    n_bins = int(round((met[-1] - met[0]) / dt))
    t_grid = t_day0 + (np.arange(n_bins) + 0.5) * dt
    unocc_g = np.interp(t_grid, met, unocc.astype(float)) > 0.5
    saa_g = np.interp(t_grid, met, in_saa.astype(float)) > 0.1
    pad = int(round(120.0 / dt))
    near_saa = np.convolve(saa_g.astype(np.int32), np.ones(2 * pad + 1, dtype=np.int32), mode="same") > 0
    clean_sky = unocc_g & (~near_saa)

    with ThreadPoolExecutor(max_workers=12) as pool:
        raws = list(pool.map(lambda i: fetch_s3_daily(scan_day, "ctime", NAI_NAMES[i]), range(12)))

    win_bkg = max(int(round(65.0 / dt)), 3 * L)
    exc = max(L, int(round(15.0 / dt)))
    num = np.zeros(n_bins)
    den = np.zeros(n_bins)
    v_any = np.zeros(n_bins, dtype=bool)
    det_c = np.zeros((12, n_bins))
    det_b = np.zeros((12, n_bins))
    det_v = np.zeros((12, n_bins))
    det_cos = np.zeros((12, n_bins))

    for i, raw in enumerate(raws):
        c, v = parse_ctime_256ms(raw, t_day0, n_bins, ch_lo, ch_hi)
        ng = np.convolve((~v).astype(np.int32), np.ones(2 * pad + 1, dtype=np.int32), mode="same") > 0 if (~v).any() else np.zeros(n_bins, dtype=bool)
        c_ang = np.interp(t_grid, met, cos_det[:, i])
        vm = v & (~ng) & (c > 2.0)
        cs_a = np.concatenate([[0.0], np.cumsum(np.where(vm, c, 0.0))])
        cs_a2 = np.concatenate([[0.0], np.cumsum(np.where(vm, c * c, 0.0))])
        cs_m = np.concatenate([[0.0], np.cumsum(vm.astype(np.float64))])
        idx = np.arange(n_bins)
        lo, hi = np.maximum(0, idx - win_bkg), np.minimum(n_bins, idx + win_bkg + 1)
        li, hi_i = np.maximum(0, idx - exc), np.minimum(n_bins, idx + exc + 1)
        sc = (cs_m[hi] - cs_m[lo]) - (cs_m[hi_i] - cs_m[li])
        sv = (cs_a[hi] - cs_a[lo]) - (cs_a[hi_i] - cs_a[li])
        sv2 = (cs_a2[hi] - cs_a2[lo]) - (cs_a2[hi_i] - cs_a2[li])
        bkg = np.where(sc > 30, sv / np.maximum(sc, 1.0), 0.0)
        v_emp = np.where(sc > 30, np.maximum(sv2 / np.maximum(sc, 1.0) - bkg * bkg, bkg), bkg)
        v_use = np.maximum(bkg, v_emp)
        w = np.where(v & (~ng) & clean_sky & (bkg > 3.0) & (c_ang > 0.30), np.maximum(c_ang, 0.0) ** 0.85, 0.0)
        num += w * np.where(v & (~ng) & (bkg > 3.0), c - bkg, 0.0)
        den += (w ** 2) * v_use
        v_any |= (w > 0.0)
        det_c[i], det_b[i], det_v[i], det_cos[i] = c, bkg, v_use, c_ang

    tn = tmpl / np.sqrt(np.sum(tmpl ** 2))
    n_fft = 1 << (n_bins + L - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(num, n_fft) * np.conj(np.fft.rfft(tn, n_fft)), n_fft)[:n_bins - L + 1]
    vmf = np.fft.irfft(np.fft.rfft(den, n_fft) * np.conj(np.fft.rfft(tn ** 2, n_fft)), n_fft)[:n_bins - L + 1]
    snr = np.where(vmf > 4.0, corr / np.sqrt(np.maximum(vmf, 1e-6)), 0.0)
    vi = np.convolve(v_any.astype(np.int32), np.ones(L, dtype=np.int32), mode="valid")
    snr = np.where(vi == L, snr, 0.0)

    k = int(np.argmax(snr))
    r256 = detrend_pearson(num[k:k + L], tmpl)
    # 12-detector sky-response chi2/11 at peak
    obs = np.array([float(np.sum((det_c[i, k:k + L] - det_b[i, k:k + L]) * tn)) for i in range(12)])
    var = np.array([float(np.sum(det_v[i, k:k + L] * (tn ** 2))) for i in range(12)])
    model_w = np.maximum(det_cos[:, k + L // 2], 0.0) ** 0.85
    amp = float(np.sum(obs * model_w / np.maximum(var, 1.0)) / max(np.sum((model_w ** 2) / np.maximum(var, 1.0)), 1e-9))
    chi2_11 = float(np.sum(((obs - amp * model_w) ** 2) / np.maximum(var, 1.0)) / 11.0)

    return {
        "scan_day": scan_day,
        "peak_utc": met_to_utc_iso(t_grid[k]),
        "snr": round(float(snr[k]), 2),
        "r256": round(r256, 3),
        "chi2_11": round(chi2_11, 2),
        "live_frac": round(float(np.mean(vi == L)), 3),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Continuous Fermi-GBM matched-filter silent-echo check.")
    p.add_argument("--tmpl-day", default="251115", help="Primary GRB date YYMMDD (default: GRB 251115A)")
    p.add_argument("--tmpl-mjd", type=float, default=60994.138920, help="Primary trigger MJD (UTC)")
    p.add_argument("--scan-day", default="251214", help="Continuous day to scan YYMMDD (default: 251214)")
    p.add_argument("--ra", type=float, default=330.210672, help="Target RA (deg)")
    p.add_argument("--dec", type=float, default=-9.162801, help="Target Dec (deg)")
    args = p.parse_args()
    res = run_blind_day_search(args.tmpl_day, args.tmpl_mjd, args.scan_day, args.ra, args.dec)
    print("Blind continuous 50-300 keV matched-filter result:", res)


if __name__ == "__main__":
    main()
