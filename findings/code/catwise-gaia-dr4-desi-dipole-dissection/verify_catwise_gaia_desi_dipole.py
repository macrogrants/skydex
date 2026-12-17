#!/usr/bin/env python3
"""
Pure-NumPy offline verification script for the CatWISE2020 x Gaia DR4 x DESI DR1
Cosmic Dipole Dissection.

Run in isolated mode (stdlib + NumPy only, < 0.5 s):
    python3 -I verify_catwise_gaia_desi_dipole.py
    python3 -I verify_catwise_gaia_desi_dipole.py --json results.json

Reproduces from scratch using `cells_nside16_catwise_gaia.csv` (1,591 Nside=16
exposure-weighted sky cells aggregating 1,324,613 CatWISE2020 W1<16.4 AGN and
867,035 Gaia DR4 PURE_VARI_AGN) and `desi_dr1_catwise_matches.csv` (638 clean
ZWARN==0 live DESI DR1 main-dark + main-bright spectroscopic matches):
  1. Secrest+2021/2022 baseline CatWISE2020 dipole & exact latitude/dust/HI4PI
     dissection (|b|>=50 deg, Planck EBV<0.025, 21-cm HI4PI<0.020, W1>=15.6).
  2. Obscured complement test (CatWISE \\ Gaia PURE_VARI_AGN = 1.00x CMB) killing
     the obscured high-bias Type-2 super-horizon dipole hypothesis.
  3. Within-sector fixed-effects bright-star halo control (16 Galactic sectors):
     CatWISE suffers a -6.8 to -7.4 sigma bright-star (G<14) loss while Gaia DR4
     on the identical pixels sits at ~0 sigma; plus 21-cm HI4PI gas-slope audit.
  4. Exact CMB-pole antipodal pair (NGC [225,270) vs SGC [45,90), matched |elat|
     and w1cov) split by |b|>=50 vs 30<=|b|<50 and Bright vs Faint W1.
  5. Paired pixel-level difference (delta_CatWISE - delta_Gaia) canceling shared
     cosmic variance across |b|, Planck EBV, and 21-cm HI4PI.
  6. Fine 0.2-mag W1 profile + pure Gaia DR4 redshift tomography + zero-LEE
     continuous unbinned slopes d<W1>/d(cos CMB) and d<z_qsoc>/d(cos CMB).
  7. Live DESI DR1 spectroscopic identity (QSO/GAL/STAR, 0.0% stars), Gaia DR4
     z_qsoc calibration (94.4% true z in [0.5, 1.5)), and exact linear-theory
     LambdaCDM clustering dipole RMS integral D_clus using Eisenstein & Hu (1998).
"""
import argparse
import csv
import json
import math
import os
import numpy as np

# Planck 2018 CMB dipole unit vector in Galactic Cartesian coordinates (l=264.021, b=+48.253)
CMB_L_DEG = 264.021
CMB_B_DEG = 48.253
CMB_HAT = np.array([
    math.cos(math.radians(CMB_B_DEG)) * math.cos(math.radians(CMB_L_DEG)),
    math.cos(math.radians(CMB_B_DEG)) * math.sin(math.radians(CMB_L_DEG)),
    math.sin(math.radians(CMB_B_DEG)),
], dtype=np.float64)

# Exact numerical Ellis-Baldwin D_CMB values pre-measured via +-5*beta Doppler flux perturbation
# on the unbinned CatWISE2020 & Gaia DR4 catalogs (including exact W1 and G boundaries):
D_CMB = {
    "cw_all":         0.00704,
    "cw_no_va":       0.00859,
    "cw_in_va":       0.00532,
    "cw_lt145":       0.00730,
    "cw_145_156":     0.00660,
    "cw_148_156":     0.00650,
    "cw_150_156":     0.00650,
    "cw_lt156":       0.00675,
    "cw_156_161":     0.00662,
    "cw_161_164":     0.00766,
    "cw_156_164":     0.00718,
    "ga_all":         0.00490,
    "ga_z05_15":      0.00460,
    "ga_z15_45":      0.00478,
}


def load_csv_dict(path):
    with open(path, "r", newline="") as fh:
        rows = list(csv.DictReader(fh))
    cols = {}
    for k in rows[0].keys():
        vals = []
        is_str = False
        for r in rows:
            s = r[k]
            if s == "" or s.lower() == "nan":
                vals.append(float("nan"))
            else:
                try:
                    vals.append(float(s))
                except ValueError:
                    is_str = True
                    break
        if is_str:
            cols[k] = np.array([r[k] for r in rows], dtype=object)
        else:
            cols[k] = np.array(vals, dtype=np.float64)
    return cols


def fit_poisson_glm_3d(y, nhat, exposure, mask, templates=None, d_cmb=0.00704):
    """Exposure-weighted quasi-Poisson IRLS 3D dipole fit: ln(mu) = ln(exposure) + b0 + d.nhat + sum c_k t_k."""
    m = mask & (exposure > 0) & np.isfinite(y)
    if templates:
        for _, t in templates:
            m = m & np.isfinite(t)
    yy = y[m].astype(np.float64)
    off = np.log(exposure[m].astype(np.float64))
    nh = nhat[m]
    cols = [np.ones(len(yy)), nh]
    if templates:
        for _, t in templates:
            tv = t[m].astype(np.float64)
            sd = float(np.std(tv))
            cols.append((tv - float(np.mean(tv))) / (sd if sd > 1e-12 else 1.0))
    X = np.column_stack(cols)
    beta = np.zeros(X.shape[1], dtype=np.float64)
    beta[0] = math.log(max(float(np.sum(yy)) / float(np.sum(exposure[m])), 1e-6))
    for _ in range(18):
        eta = np.clip(off + X @ beta, -20.0, 20.0)
        mu = np.exp(eta)
        H = X.T @ (mu[:, None] * X)
        g = X.T @ (yy - mu)
        step = np.linalg.solve(H, g)
        beta += step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    mu = np.exp(np.clip(off + X @ beta, -20.0, 20.0))
    dof = max(len(yy) - X.shape[1], 1)
    phi = float(np.sum((yy - mu) ** 2 / np.maximum(mu, 1e-12)) / dof)
    cov = np.linalg.inv(X.T @ (mu[:, None] * X)) * max(phi, 1.0)
    d = beta[1:4]
    dcov = cov[1:4, 1:4]
    amp = float(np.linalg.norm(d))
    u_hat = d / max(amp, 1e-15)
    e_amp = math.sqrt(max(float(u_hat @ dcov @ u_hat), 0.0))
    l_deg = math.degrees(math.atan2(d[1], d[0])) % 360.0
    b_deg = math.degrees(math.asin(max(-1.0, min(1.0, d[2] / max(amp, 1e-15)))))
    ang = math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(u_hat, CMB_HAT))))))
    d_par = float(np.dot(d, CMB_HAT))
    e_par = math.sqrt(max(float(CMB_HAT @ dcov @ CMB_HAT), 0.0))
    return {
        "N": int(round(float(np.sum(yy)))),
        "N_cells": int(np.sum(m)),
        "D_cmb": d_cmb,
        "D_amp": amp,
        "e_amp": e_amp,
        "l_deg": l_deg,
        "b_deg": b_deg,
        "ang_CMB_deg": ang,
        "D_par": d_par,
        "e_par": e_par,
        "ratio_CMB": d_par / d_cmb,
        "z_vs_CMB": (d_par - d_cmb) / max(e_par, 1e-12),
        "phi": phi,
        "d_vec": d.tolist(),
    }


def fit_poisson_glm_1d(y, cos_c, exposure, mask, templates=None, d_cmb=0.00704):
    """Exposure-weighted quasi-Poisson IRLS 1D CMB-axis dipole fit: ln(mu) = ln(exposure) + b0 + D_1D * cos(theta_CMB) + sum c_k t_k."""
    m = mask & (exposure > 0) & np.isfinite(y)
    if templates:
        for _, t in templates:
            m = m & np.isfinite(t)
    yy = y[m].astype(np.float64)
    off = np.log(exposure[m].astype(np.float64))
    cols = [np.ones(len(yy)), cos_c[m]]
    if templates:
        for _, t in templates:
            tv = t[m].astype(np.float64)
            sd = float(np.std(tv))
            cols.append((tv - float(np.mean(tv))) / (sd if sd > 1e-12 else 1.0))
    X = np.column_stack(cols)
    beta = np.zeros(X.shape[1], dtype=np.float64)
    beta[0] = math.log(max(float(np.sum(yy)) / float(np.sum(exposure[m])), 1e-6))
    for _ in range(18):
        eta = np.clip(off + X @ beta, -20.0, 20.0)
        mu = np.exp(eta)
        step = np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (yy - mu))
        beta += step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    mu = np.exp(np.clip(off + X @ beta, -20.0, 20.0))
    dof = max(len(yy) - X.shape[1], 1)
    phi = float(np.sum((yy - mu) ** 2 / np.maximum(mu, 1e-12)) / dof)
    cov = np.linalg.inv(X.T @ (mu[:, None] * X)) * max(phi, 1.0)
    d1 = float(beta[1])
    e1 = math.sqrt(max(float(cov[1, 1]), 0.0))
    return {
        "N": int(round(float(np.sum(yy)))),
        "D_cmb": d_cmb,
        "D_1D": d1,
        "e_1D": e1,
        "ratio_CMB": d1 / d_cmb,
        "z_vs_CMB": (d1 - d_cmb) / max(e1, 1e-12),
        "phi": phi,
    }


def fit_slope_with_fixed_sectors(y, exposure, mask, sec_id, extra_tpl, ebv_arr, var_arr):
    """Within-sector fixed-effects quasi-Poisson GLM (16 Galactic sector intercepts -> zero dipole degeneracy)."""
    m = mask & (exposure > 0) & np.isfinite(y) & np.isfinite(extra_tpl) & np.isfinite(ebv_arr) & np.isfinite(var_arr)
    yy = y[m].astype(np.float64)
    off = np.log(exposure[m].astype(np.float64))
    s_ids = sec_id[m].astype(np.int64)
    uniq = np.unique(s_ids)
    D_sec = np.zeros((len(yy), len(uniq)), dtype=np.float64)
    for j, u in enumerate(uniq):
        D_sec[s_ids == u, j] = 1.0
    X = np.column_stack([
        D_sec,
        extra_tpl[m] - np.mean(extra_tpl[m]),
        ebv_arr[m] - np.mean(ebv_arr[m]),
        var_arr[m] - np.mean(var_arr[m]),
    ])
    beta = np.zeros(X.shape[1], dtype=np.float64)
    beta[:len(uniq)] = math.log(max(float(np.sum(yy)) / float(np.sum(exposure[m])), 1e-6))
    for _ in range(18):
        mu = np.exp(np.clip(off + X @ beta, -20.0, 20.0))
        step = np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (yy - mu))
        beta += step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    mu = np.exp(np.clip(off + X @ beta, -20.0, 20.0))
    phi = float(np.sum((yy - mu) ** 2 / np.maximum(mu, 1e-12)) / max(len(yy) - X.shape[1], 1))
    cov = np.linalg.inv(X.T @ (mu[:, None] * X)) * max(phi, 1.0)
    b_val = float(beta[-1])
    se_val = math.sqrt(max(float(cov[-1, -1]), 0.0))
    return {"slope": b_val, "se": se_val, "z": b_val / max(se_val, 1e-12), "N": int(round(float(np.sum(yy)))), "phi": phi}


def compute_lcdm_clustering_dipole_rms(zs):
    """Exact pure-NumPy linear-theory LambdaCDM clustering dipole RMS (Planck 2018 + Eisenstein & Hu 1998)."""
    zs = np.asarray(zs, dtype=np.float64)
    zs = zs[(zs > 0.002) & (zs < 4.8)]
    H0 = 67.4; h = H0 / 100.0; Om = 0.315; Ol = 1.0 - Om; Ob = 0.0493; ns = 0.965
    zgrid = np.linspace(0.0, 5.0, 4001)
    Ez = np.sqrt(Om * (1.0 + zgrid) ** 3 + Ol)
    cum = np.cumsum(np.concatenate([[0.0], 0.5 * (1.0 / Ez[:-1] + 1.0 / Ez[1:]) * np.diff(zgrid)])) * (299792.458 / H0)
    chis = np.interp(zs, zgrid, cum)

    def d_raw(z):
        a = 1.0 / (1.0 + z)
        omz = Om / (Om + Ol * a ** 3)
        olz = 1.0 - omz
        return 2.5 * a * omz / (omz ** (4.0 / 7.0) - olz + (1.0 + 0.5 * omz) * (1.0 + olz / 70.0))

    Dz = d_raw(zs) / d_raw(0.0)
    bz = np.maximum(1.2, 0.278 * ((1.0 + zs) ** 2 - 6.565) + 2.393)

    k = np.logspace(-5.0, 0.5, 2500)
    s_eh = 44.5 * math.log(9.83 / (Om * h * h)) / math.sqrt(1.0 + 10.0 * (Ob * h * h) ** 0.75)
    alpha_g = 1.0 - 0.328 * math.log(431.0 * Om * h * h) * (Ob / Om) + 0.38 * math.log(22.3 * Om * h * h) * (Ob / Om) ** 2
    gamma_eff = Om * h * (alpha_g + (1.0 - alpha_g) / (1.0 + (0.43 * k * s_eh) ** 4))
    q = k * (2.7255 / 2.7) ** 2 / (gamma_eff * h)
    L0 = np.log(2.0 * math.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    T_k = L0 / (L0 + C0 * q ** 2)
    P_raw = (k ** ns) * (T_k ** 2)
    x8 = k * (8.0 / h)
    W8 = 3.0 * (np.sin(x8) - x8 * np.cos(x8)) / (x8 ** 3)
    trapz = getattr(np, "trapezoid", np.trapz)
    sig8_raw = math.sqrt(float(trapz(k ** 2 * P_raw * W8 ** 2 / (2.0 * math.pi ** 2), k)))
    P_k = P_raw * (0.811 / sig8_raw) ** 2

    # Exact spherical Bessel j_1(x) = sin(x)/x^2 - cos(x)/x in pure NumPy
    W1 = np.zeros_like(k)
    w_src = bz * Dz
    for i0 in range(0, len(k), 250):
        x = np.outer(k[i0:i0 + 250], chis)
        j1 = np.where(x > 1e-4, np.sin(x) / (x * x) - np.cos(x) / x, x / 3.0)
        W1[i0:i0 + 250] = (j1 @ w_src) / len(zs)
    C1 = (2.0 / math.pi) * float(trapz(k ** 2 * P_k * W1 ** 2, k))
    return {
        "D_clus_3D_rms": math.sqrt(9.0 / (4.0 * math.pi) * C1),
        "D_clus_1D_rms": math.sqrt(3.0 / (4.0 * math.pi) * C1),
        "mean_bias": float(np.mean(bz)),
    }


def main():
    ap = argparse.ArgumentParser(description="Verify CatWISE2020 x Gaia DR4 x DESI DR1 cosmic dipole dissection.")
    ap.add_argument("--json", type=str, default=None, help="Optional path to save JSON summary.")
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    c = load_csv_dict(os.path.join(here, "cells_nside16_catwise_gaia.csv"))
    sp = load_csv_dict(os.path.join(here, "desi_dr1_catwise_matches.csv"))

    nhat = np.column_stack([c["nx"], c["ny"], c["nz"]])
    cos_c = nhat @ CMB_HAT
    l_deg = c["l_deg"]; b_deg = c["b_deg"]; abs_b = np.abs(b_deg)
    abs_el = c["abs_elat"]
    plk = c["ebv_plk"]; csfd = c["ebv_csfd"]; hi = c["ebv_hi4pi"]
    bright = c["bright_sub"]; star = c["star_sub"]; nobs = c["nobs_al"]
    nsub_sec = c["nsub_sec"]; nsub_seca = c["nsub_seca"]; nsub_jnt = c["nsub_jnt"]
    hp16 = c["hp16"].astype(np.int64); anti16 = c["anti_hp16"].astype(np.int64)
    hp_to_row = {int(h): i for i, h in enumerate(hp16)}

    out = {"verdict": {}}

    print("=== 1. SECREST CATWISE2020 BASELINE & LATITUDE / DUST / HI4PI DISSECTION (Nside=16, exact exposure) ===")
    t_el = [("abs_elat", abs_el)]
    sec_m = nsub_sec > 0
    seca_m = nsub_seca > 0
    jnt_m = nsub_jnt > 0

    def run_both(key, label, y, exp, m, tpls, dcmb):
        f3 = fit_poisson_glm_3d(y, nhat, exp, m, tpls, dcmb)
        f1 = fit_poisson_glm_1d(y, cos_c, exp, m, tpls, dcmb)
        out[key] = {"3D": f3, "1D": f1}
        print(f"  {label:46s} N={f3['N']:7,d} | 3D={f3['D_par']:+.5f}±{f3['e_par']:.5f} ({f3['ratio_CMB']:+.2f}x, {f3['z_vs_CMB']:+5.2f}s) | 1D={f1['D_1D']:+.5f}±{f1['e_1D']:.5f} ({f1['ratio_CMB']:+.2f}x, {f1['z_vs_CMB']:+5.2f}s)")

    run_both("cw_full_sec",       "Full Secrest |b|>=30 (raw +|elat|)",          c["cw_all"],   nsub_sec,  sec_m,                       t_el, D_CMB["cw_all"])
    run_both("cw_sec_anti",       "Full Secrest antipodal |b|>=30",              c["cw_all_a"], nsub_seca, seca_m,                      t_el, D_CMB["cw_all"])
    run_both("cw_midlat_30_50",   "Mid-Lat Belt 30<=|b|<50 (antipodal)",         c["cw_all_a"], nsub_seca, seca_m & (abs_b < 50.0),     t_el, D_CMB["cw_all"])
    run_both("cw_polar_ge50",     "Polar Caps |b|>=50 (antipodal)",              c["cw_all_a"], nsub_seca, seca_m & (abs_b >= 50.0),    t_el, D_CMB["cw_all"])
    run_both("cw_plk_lt025",      "Clean Dust Planck EBV<0.025 (exact subpix)",  c["cw_plk_lo"], c["nsub_plk_lo"], c["nsub_plk_lo"] > 0, t_el, D_CMB["cw_all"])
    run_both("cw_plk_ge025",      "Dusty Sky Planck EBV>=0.025 (exact subpix)",  c["cw_plk_hi"], c["nsub_plk_hi"], c["nsub_plk_hi"] > 0, t_el, D_CMB["cw_all"])
    run_both("cw_hi_lt020",       "Clean 21-cm HI4PI<0.020 (exact subpix)",      c["cw_hi_lo"],  c["nsub_hi_lo"],  c["nsub_hi_lo"] > 0,  t_el, D_CMB["cw_all"])
    run_both("cw_hi_ge020",       "Gas-Rich 21-cm HI4PI>=0.020 (exact subpix)",  c["cw_hi_hi"],  c["nsub_hi_hi"],  c["nsub_hi_hi"] > 0,  t_el, D_CMB["cw_all"])

    print("\n=== 2. OBSCURED COMPLEMENT (CATWISE \\ GAIA VARI_AGN) & W1 SHELL DISSECTION ===")
    cw_145_156 = c["cw_145_148_a"] + c["cw_148_150_a"] + c["cw_150_152_a"] + c["cw_152_154_a"] + c["cw_154_156_a"]
    cw_148_156 = c["cw_148_150_a"] + c["cw_150_152_a"] + c["cw_152_154_a"] + c["cw_154_156_a"]
    cw_156_164 = c["cw_156_158_a"] + c["cw_158_160_a"] + c["cw_160_162_a"] + c["cw_162_164_a"]
    t_jnt = [("abs_elat", abs_el), ("plk", plk), ("nobs", nobs)]

    run_both("cw_no_va",          "CatWISE \\ Gaia PURE_VARI_AGN (OBSCURED)",    c["cw_no_va"],  nsub_jnt,  jnt_m,                       t_jnt, D_CMB["cw_no_va"])
    run_both("cw_fn_nogaia_50",   "Faint W1[15.6,16.4) NO_Gaia |b|>=50",         c["cw_fn_nogaia"], nsub_jnt, jnt_m & (abs_b >= 50.0), t_el,  0.0080)
    run_both("cw_faint68_ge30",   "Faint 68% W1[15.6,16.4) |b|>=30 (anti)",      cw_156_164,     nsub_seca, seca_m,                     t_el,  D_CMB["cw_156_164"])
    run_both("cw_faint68_ge50",   "Faint 68% W1[15.6,16.4) |b|>=50 (anti)",      cw_156_164,     nsub_seca, seca_m & (abs_b >= 50.0),   t_el,  D_CMB["cw_156_164"])
    run_both("cw_bright_145_156", "Bright 26% W1[14.5,15.6) |b|>=30 (anti)",     cw_145_156,     nsub_seca, seca_m,                     t_el,  D_CMB["cw_145_156"])
    run_both("cw_bright_145_50",  "Bright 26% W1[14.5,15.6) |b|>=50 (anti)",     cw_145_156,     nsub_seca, seca_m & (abs_b >= 50.0),   t_el,  D_CMB["cw_145_156"])
    run_both("cw_bright_148_50",  "Bright W1[14.8,15.6) |b|>=50 (anti)",         cw_148_156,     nsub_seca, seca_m & (abs_b >= 50.0),   t_el,  D_CMB["cw_148_156"])

    print("\n=== 3. WITHIN-SECTOR BRIGHT-STAR HALO CONTROL (16 GALACTIC SECTORS) & HI4PI GAS-SLOPE AUDIT ===")
    sec_id = (b_deg < 0.0).astype(np.int64) * 8 + (l_deg // 45.0).astype(np.int64)
    br_k = bright / 1000.0
    h_cw_all = fit_slope_with_fixed_sectors(c["cw_jnt"],    nsub_jnt, jnt_m, sec_id, abs_el, plk, br_k)
    h_cw_fn  = fit_slope_with_fixed_sectors(c["cw_jnt_fn"], nsub_jnt, jnt_m, sec_id, abs_el, plk, br_k)
    h_ga_ctl = fit_slope_with_fixed_sectors(c["ga_all"],    nsub_jnt, jnt_m, sec_id, nobs,   plk, br_k)
    diff_halo = h_cw_fn["slope"] - h_ga_ctl["slope"]
    ediff_halo = math.hypot(h_cw_fn["se"], h_ga_ctl["se"])
    out["halo_control"] = {
        "cw_all": h_cw_all, "cw_faint": h_cw_fn, "gaia_control": h_ga_ctl,
        "cw_faint_minus_gaia": {"diff": diff_halo, "se": ediff_halo, "z": diff_halo / ediff_halo},
    }
    print(f"  CatWISE ALL (G<14 /1k stars):   {h_cw_all['slope']:+.5f}±{h_cw_all['se']:.5f} ({h_cw_all['z']:+5.2f}s)")
    print(f"  CatWISE FAINT (G<14 /1k stars): {h_cw_fn['slope']:+.5f}±{h_cw_fn['se']:.5f} ({h_cw_fn['z']:+5.2f}s)")
    print(f"  Gaia DR4 CONTROL (0.1\" PSF):   {h_ga_ctl['slope']:+.5f}±{h_ga_ctl['se']:.5f} ({h_ga_ctl['z']:+5.2f}s)")
    print(f"  Contrast (CW_FAINT - Gaia):     {diff_halo:+.5f}±{ediff_halo:.5f} ({diff_halo/ediff_halo:+5.2f}s)")

    # 21-cm HI4PI gas-slope audit on Full Secrest mask (ALL, CMB hemi, Anti-CMB hemi)
    hi_slopes = {}
    for tag, hm in [("all", sec_m), ("cmb_hemi", sec_m & (cos_c > 0)), ("anticmb_hemi", sec_m & (cos_c < 0))]:
        m_h = hm & np.isfinite(hi) & (c["nsub_hi"] > 0)
        yy = c["cw_all"][m_h]
        off = np.log(nsub_sec[m_h])
        X = np.column_stack([np.ones(len(yy)), hi[m_h], abs_el[m_h] - np.mean(abs_el[m_h])])
        bt = np.zeros(3); bt[0] = math.log(float(np.sum(yy)) / float(np.sum(nsub_sec[m_h])))
        for _ in range(15):
            mu = np.exp(np.clip(off + X @ bt, -20, 20))
            bt += np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (yy - mu))
        mu = np.exp(np.clip(off + X @ bt, -20, 20))
        phi = float(np.sum((yy - mu) ** 2 / np.maximum(mu, 1e-12)) / max(len(yy) - 3, 1))
        se = math.sqrt(float((np.linalg.inv(X.T @ (mu[:, None] * X)) * max(phi, 1.0))[1, 1]))
        hi_slopes[tag] = {"dlnN_dHI4PI": float(bt[1]), "se": se, "z": float(bt[1] / se)}
        print(f"  HI4PI 21-cm slope ({tag:12s}): dlnN/dEBV_HI4PI = {bt[1]:+.3f}±{se:.3f} ({bt[1]/se:+5.1f}s)")
    out["hi4pi_slopes"] = hi_slopes

    print("\n=== 4. EXACT CMB-POLE ANTIPODAL PAIR: NGC [225,270) vs SGC [45,90) ===")
    p_ngc_idx, p_sgc_idx = [], []
    for i in range(len(hp16)):
        if nsub_jnt[i] > 0 and b_deg[i] >= 30.0 and 225.0 <= l_deg[i] < 270.0:
            j = hp_to_row.get(int(anti16[i]))
            if j is not None and nsub_jnt[j] > 0:
                p_ngc_idx.append(i); p_sgc_idx.append(j)
    p_ngc_idx = np.array(p_ngc_idx); p_sgc_idx = np.array(p_sgc_idx)
    mean_cos_pair = float(np.mean(cos_c[p_ngc_idx]))
    antipodes = {}
    for tag, arr, lat_cond in [
        ("polar_ge50",  c["cw_jnt"],         b_deg[p_ngc_idx] >= 50.0),
        ("midlat_30_50", c["cw_jnt"],        b_deg[p_ngc_idx] < 50.0),
        ("faint_161_164", c["cw_jnt_161_164"], np.ones(len(p_ngc_idx), dtype=bool)),
        ("bright_148_156", c["cw_jnt_148_156"], np.ones(len(p_ngc_idx), dtype=bool)),
        ("gaia_all_pair", c["ga_all"],       np.ones(len(p_ngc_idx), dtype=bool)),
    ]:
        ni = p_ngc_idx[lat_cond]; si = p_sgc_idx[lat_cond]
        n_n = float(np.sum(arr[ni])); n_s = float(np.sum(arr[si]))
        d_est = ((n_n - n_s) / (n_n + n_s)) / mean_cos_pair
        e_est = (1.0 / math.sqrt(n_n + n_s)) / mean_cos_pair
        dc_ref = D_CMB["ga_all"] if "gaia" in tag else D_CMB["cw_all"]
        antipodes[tag] = {"N_NGC": int(n_n), "N_SGC": int(n_s), "D_est": d_est, "e_est": e_est, "z_vs_CMB": (d_est - dc_ref) / e_est}
        print(f"  Antipode {tag:15s}: N_NGC={int(n_n):6,d} N_SGC={int(n_s):6,d} | D_est={d_est:+.5f}±{e_est:.5f} ({d_est/dc_ref:+.2f}x, z={(d_est-dc_ref)/e_est:+5.2f}s)")
    out["cmb_antipodal_pair"] = antipodes

    print("\n=== 5. PAIRED PIXEL-LEVEL DIFFERENCE (delta_CatWISE - delta_Gaia; COSMIC VARIANCE CANCELS!) ===")
    # Exposure-normalized & detrended relative overdensities inside jnt_m
    def detrend_rel(y, exp, m, tpl_v):
        yy = y[m]; off = np.log(exp[m])
        X = np.column_stack([np.ones(len(yy)), tpl_v[m] - np.mean(tpl_v[m])])
        bt = np.zeros(2); bt[0] = math.log(float(np.sum(yy)) / float(np.sum(exp[m])))
        for _ in range(15):
            mu = np.exp(np.clip(off + X @ bt, -20, 20))
            bt += np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (yy - mu))
        rate = np.zeros(len(y), dtype=np.float64)
        rate[m] = (y[m] / exp[m]) * np.exp(-bt[1] * (tpl_v[m] - np.mean(tpl_v[m])))
        return rate

    r_cw = detrend_rel(c["cw_jnt"], nsub_jnt, jnt_m, abs_el)
    r_ga = detrend_rel(c["ga_all"], nsub_jnt, jnt_m, nobs)
    paired = {}
    exp_diff = D_CMB["cw_all"] - D_CMB["ga_all"]
    for tag, pm in [
        ("all_ge30", jnt_m),
        ("midlat_30_50", jnt_m & (abs_b < 50.0)),
        ("polar_ge50", jnt_m & (abs_b >= 50.0)),
        ("plk_lt025", jnt_m & (plk < 0.025)),
        ("plk_ge025", jnt_m & (plk >= 0.025)),
        ("hi_lt020", jnt_m & np.isfinite(hi) & (hi < 0.020)),
        ("hi_ge020", jnt_m & np.isfinite(hi) & (hi >= 0.020)),
    ]:
        w = nsub_jnt[pm]
        m_cw = float(np.average(r_cw[pm], weights=w)); m_ga = float(np.average(r_ga[pm], weights=w))
        yd = (r_cw[pm] / m_cw) - (r_ga[pm] / m_ga)
        X = np.column_stack([np.ones(len(yd)), nhat[pm]])
        W = w / np.mean(w)
        cov = np.linalg.inv(X.T @ (W[:, None] * X))
        bt = cov @ (X.T @ (W * yd))
        s2 = float(np.sum(W * (yd - X @ bt) ** 2) / max(len(yd) - 4, 1))
        dcov = cov[1:4, 1:4] * s2
        dp = float(np.dot(bt[1:4], CMB_HAT))
        ep = math.sqrt(max(float(CMB_HAT @ dcov @ CMB_HAT), 0.0))
        paired[tag] = {"D_par_diff": dp, "e_par": ep, "z_vs_LCDM": (dp - exp_diff) / ep}
        print(f"  Paired CW-Gaia ({tag:13s}): D_par={dp:+.5f}±{ep:.5f} (exp={exp_diff:+.5f}, z={(dp-exp_diff)/ep:+5.2f}s)")
    out["paired_cw_minus_gaia"] = paired

    print("\n=== 6. PURE GAIA DR4 REDSHIFT TOMOGRAPHY & ZERO-LEE CONTINUOUS EVOLUTION TESTS ===")
    t_g = [("nobs", nobs)]
    ga_05_15 = c["ga_z05_10"] + c["ga_z10_15"]
    ga_15_45 = c["ga_z15_22"] + c["ga_z22_45"]
    ga_tomo = {}
    for tag, ylo, yhi, gm in [
        ("ga_ge30", ga_05_15, ga_15_45, jnt_m),
        ("ga_ge50", ga_05_15, ga_15_45, jnt_m & (abs_b >= 50.0)),
        ("ga_br195", c["ga_br_z05_15"], c["ga_br_z15_45"], jnt_m),
        ("ga_c1_ge50", c["ga_c1_z05_15"], c["ga_c1_z15_45"], jnt_m & (abs_b >= 50.0)),
    ]:
        f_lo = fit_poisson_glm_1d(ylo, cos_c, nsub_jnt, gm, t_g, D_CMB["ga_z05_15"])
        f_hi = fit_poisson_glm_1d(yhi, cos_c, nsub_jnt, gm, t_g, D_CMB["ga_z15_45"])
        df = f_lo["D_1D"] - f_hi["D_1D"]; edf = math.hypot(f_lo["e_1D"], f_hi["e_1D"])
        ga_tomo[tag] = {"z05_15": f_lo, "z15_45": f_hi, "diff": df, "e_diff": edf, "z_diff": df / edf}
        print(f"  {tag:12s}: z[0.5,1.5)={f_lo['D_1D']:+.5f}±{f_lo['e_1D']:.5f} | z[1.5,4.5)={f_hi['D_1D']:+.5f}±{f_hi['e_1D']:.5f} | DIFF={df:+.5f}±{edf:.5f} ({df/edf:+5.2f}s)")
    out["gaia_z_tomography"] = ga_tomo

    # Zero-LEE fine W1 linear trend across [14.5, 16.4) at |b|>=30 and |b|>=50
    w_bins = [
        (14.65, "cw_145_148_a"), (14.90, "cw_148_150_a"), (15.10, "cw_150_152_a"),
        (15.30, "cw_152_154_a"), (15.50, "cw_154_156_a"), (15.70, "cw_156_158_a"),
        (15.90, "cw_158_160_a"), (16.10, "cw_160_162_a"), (16.30, "cw_162_164_a"),
    ]
    wm = np.array([b[0] for b in w_bins])
    lee_res = {}
    for mtag, mm in [("ge30", seca_m), ("ge50", seca_m & (abs_b >= 50.0))]:
        ds, es = [], []
        for _, colk in w_bins:
            f1 = fit_poisson_glm_1d(c[colk], cos_c, nsub_seca, mm, t_el, 0.0070)
            ds.append(f1["D_1D"]); es.append(f1["e_1D"])
        ds = np.array(ds); es = np.array(es); W = 1.0 / es ** 2
        X = np.column_stack([np.ones(len(wm)), wm - 15.8])
        cov = np.linalg.inv(X.T @ (W[:, None] * X))
        bt = cov @ (X.T @ (W * ds))
        se = math.sqrt(float(cov[1, 1]))
        lee_res[f"w1_slope_{mtag}"] = {"dD_dW1": float(bt[1]), "se": se, "z": float(bt[1] / se)}
        print(f"  Zero-LEE CatWISE W1 linear slope ({mtag}): dD/dW1 = {bt[1]:+.5f}±{se:.5f} ({bt[1]/se:+5.2f}s)")

    # Zero-LEE cell-weighted unbinned <W1> and <z_qsoc> slopes along cos(CMB)!
    for tag, cnt_k, sum_k, mm, tpl_v in [
        ("cw_mean_w1_ge30", "w1_cnt_u", "w1_sum_u", seca_m, abs_el),
        ("cw_mean_w1_ge50", "w1_cnt_u", "w1_sum_u", seca_m & (abs_b >= 50.0), abs_el),
        ("ga_mean_z_ge30",  "z_cnt_u",  "z_sum_u",  jnt_m,  nobs),
        ("ga_mean_z_ge50",  "z_cnt_u",  "z_sum_u",  jnt_m & (abs_b >= 50.0), nobs),
    ]:
        ok = mm & (c[cnt_k] > 0)
        w = c[cnt_k][ok]; ybar = c[sum_k][ok] / w
        X = np.column_stack([np.ones(len(ybar)), cos_c[ok], tpl_v[ok] - np.mean(tpl_v[ok])])
        cov = np.linalg.inv(X.T @ (w[:, None] * X))
        bt = cov @ (X.T @ (w * ybar))
        s2 = float(np.sum(w * (ybar - X @ bt) ** 2) / max(len(ybar) - 3, 1))
        se = math.sqrt(float(cov[1, 1] * s2))
        lee_res[tag] = {"slope": float(bt[1]), "se": se, "z": float(bt[1] / se), "N": int(np.sum(w))}
        print(f"  Zero-LEE unbinned {tag:16s} (N={int(np.sum(w)):7,d}): slope = {bt[1]:+.5f}±{se:.5f} ({bt[1]/se:+5.2f}s)")
    out["zero_lee_evolution"] = lee_res

    print("\n=== 7. LIVE DESI DR1 SPECTROSCOPIC IDENTITY & EXACT LCDM CLUSTERING DIPOLE BUDGET ===")
    st = sp["desi_type"]; dz = sp["desi_z"]; sw1 = sp["w1"]
    in_q = sp["in_gaia_qso"] > 0.5; in_v = sp["in_gaia_va"] > 0.5; szq = sp["z_qsoc"]
    desi_summary = {}
    for key, lbl, sel in [
        ("all",        "ALL CatWISE (W1<16.4)",     np.ones(len(dz), dtype=bool)),
        ("w1_lt145",   "W1 < 14.5 (local tail!)",   sw1 < 14.5),
        ("w1_145_156", "W1 [14.5, 15.6)",           (sw1 >= 14.5) & (sw1 < 15.6)),
        ("w1_156_161", "W1 [15.6, 16.1)",           (sw1 >= 15.6) & (sw1 < 16.1)),
        ("w1_161_164", "W1 [16.1, 16.4)",           (sw1 >= 16.1) & (sw1 < 16.4)),
        ("cw_in_gaia", "CatWISE ∩ Gaia QSO",        in_q),
        ("cw_no_gaia", "CatWISE \\ Gaia (OBSCURED)", ~in_q),
        ("ga_z05_15",  "Gaia z_qsoc [0.5, 1.5)",    in_v & np.isfinite(szq) & (szq >= 0.5) & (szq < 1.5)),
        ("ga_z15_45",  "Gaia z_qsoc [1.5, 4.5)",    in_v & np.isfinite(szq) & (szq >= 1.5) & (szq < 4.5)),
    ]:
        zs = dz[sel]; ts = st[sel]
        clus = compute_lcdm_clustering_dipole_rms(zs)
        rec = {
            "N_spec": int(np.sum(sel)),
            "QSO_pct": 100.0 * float(np.mean(ts == "QSO")),
            "GAL_pct": 100.0 * float(np.mean(ts == "GALAXY")),
            "STAR_pct": 100.0 * float(np.mean(ts == "STAR")),
            "med_z": float(np.median(zs)),
            "z_lt03_pct": 100.0 * float(np.mean(zs < 0.3)),
            "z_lt05_pct": 100.0 * float(np.mean(zs < 0.5)),
            "z_05_15_pct": 100.0 * float(np.mean((zs >= 0.5) & (zs < 1.5))),
            "z_ge15_pct": 100.0 * float(np.mean(zs >= 1.5)),
            **clus,
        }
        desi_summary[key] = rec
        print(f"  {lbl:28s} N={rec['N_spec']:3d} | QSO={rec['QSO_pct']:5.1f}% GAL={rec['GAL_pct']:4.1f}% STAR={rec['STAR_pct']:3.1f}% | med_z={rec['med_z']:.3f} z<0.3:{rec['z_lt03_pct']:4.1f}% z[0.5,1.5]:{rec['z_05_15_pct']:4.1f}% | D_clus_1D={rec['D_clus_1D_rms']:.5f}")
    out["desi_dr1_audit"] = desi_summary

    if args.json:
        with open(args.json, "w") as fj:
            json.dump(out, fj, indent=2)
        print(f"\n[SAVED] {args.json}")


if __name__ == "__main__":
    main()
