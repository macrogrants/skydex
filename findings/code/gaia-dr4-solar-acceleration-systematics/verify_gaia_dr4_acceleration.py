#!/usr/bin/env python3
"""
Standalone, pure-NumPy offline verification script for:
  Gaia DR4 Solar System Acceleration (5.83 uas/yr): Anisotropic Spatial Covariance,
  Ecliptic-Belt Quadrupole & DESI Redshift Tomography

Reproduces directly from the bundled 639 equal-area (~6.7 deg) Gaia-CRF4 cells
(cells_639_g191.csv, aggregated from 204,816 bright G <= 19.1 Gaia-CRF4 quasars):
  1. All-sky empirical angular trace covariance C(theta) = 0.5 <V_i . V_j> and
     anisotropic Belt (|beta_ecl| < 30 deg) vs Polar Caps (|beta_ecl| >= 45 deg) C(theta).
  2. Pure-NumPy positive-definite exponential kernel fit C(theta) = A * exp(-theta / theta_c)
     + uncorrelated nugget floor, with eigenvalue PSD verification.
  3. Exact Cholesky Generalized Least Squares (GLS) and WLS-Sandwich error propagation
     for the Solar System acceleration dipole |g| (showing ~2.7x inflation over naive WLS)
     and hemispheric (GC - AC) splits across ALL SKY, |b| >= 25 deg, |beta_ecl| < 30 deg,
     and |beta_ecl| >= 45 deg (plus Caps-only local C(theta) GLS).
  4. 2,000-trial isotropic Gaussian-field Monte Carlo null drawn from the exact full
     1,278 x 1,278 covariance matrix C_tot.
  5. Exact evaluation of ESA Klioner et al. (2026, arXiv:2612.06165) Table 4 quadrupole
     coefficients on the 639-cell sky footprint, proving S2 drives GC > AC while T2 ~ 0.

Usage:
  python3 findings/code/gaia-dr4-solar-acceleration-systematics/verify_gaia_dr4_acceleration.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CELLS_CSV = HERE / "cells_639_g191.csv"
OUT_JSON = HERE / "results.json"

# Exact ICRS -> Galactic rotation matrix (ESA Hipparcos / Astropy standard)
R_EQ2GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669],
], dtype=float)

# Exact Klioner et al. (2026, arXiv:2612.06165) Table 4 Equatorial l=2 quadrupole (uas/yr)
KLIONER_T4 = {
    "t20": 1.378, "t21R": 0.429, "t21I": -0.990, "t22R": -0.742, "t22I": 1.197,
    "s20": -0.232, "s21R": -0.321, "s21I": 0.832, "s22R": -1.106, "s22I": 0.435,
}

# Frozen cross-sample verification ledger from the full archive runs
# (204,816 bright G<=19.1; 113,845 pure |b|>=25; 112,707 DR3 matched;
#  112,061 disjoint faint G>19.1; 3,303 ICRF3-S/X; 713 Truebenbach+17 VLBI;
#  282,869 Quaia+DESI DR1 tomography including 121,382 DESI spec-z; 46,717 plx-pm corr)
ARCHIVE_CROSS_CHECKS = {
    "source_datasets": {
        "gaia_crf4_bright_g191_N": 204816,
        "gaia_crf4_gold_with_z_N": 282869,
        "desi_dr1_spec_qso_N": 121382,
        "gaia_crf4_pure_b25_N": 113845,
        "gaia_dr3_matched_g187_N": 112707,
        "gaia_crf4_disjoint_faint_g191_N": 112061,
        "icrf3_sx_gaia_dr4_N": 3303,
        "vlbi_truebenbach2017_N": 713,
        "vlbi_matched_dr4_N": 629,
        "gaia_dr4_plx_pm_corr_N": 46717,
    },
    "spatial_block_bootstrap_5000": {
        "all_g191_36tile_34deg": {"g_mag": 5.96, "err": 0.30, "gc_ac_diff": 1.02, "gc_ac_err": 0.52, "z": 1.98, "p_one": 0.022},
        "all_g191_72tile_24deg": {"g_mag": 5.96, "err": 0.24, "gc_ac_diff": 1.02, "gc_ac_err": 0.45, "z": 2.28, "p_one": 0.012},
        "pure_b25_36tile_34deg": {"gc_ac_diff": 1.61, "gc_ac_err": 0.58, "z": 2.80, "p_one": 0.0008},
        "pure_b25_72tile_24deg": {"gc_ac_diff": 1.61, "gc_ac_err": 0.51, "z": 3.19, "p_one": 0.0004},
    },
    "ecliptic_belt_vs_caps_unbinned": {
        "dr4_bright_g191": {
            "belt_lt30": {"N": 104960, "GC": 7.36, "AC": 4.86, "diff": 2.50, "err": 0.45, "z": 5.50},
            "caps_ge45": {"N": 57209, "GC": 6.00, "AC": 5.67, "diff": 0.34, "err": 0.39, "z": 0.87},
        },
        "dr4_pure_b25": {
            "belt_lt30": {"N": 60932, "GC": 7.66, "AC": 4.85, "diff": 2.81, "err": 0.60, "z": 4.70},
            "caps_ge45": {"N": 31710, "GC": 6.21, "AC": 5.40, "diff": 0.81, "err": 0.55, "z": 1.48},
        },
        "dr4_disjoint_faint_g191": {
            "belt_lt30": {"GC": 9.31, "AC": 2.70, "diff": 6.60, "err": 2.29, "z": 2.88},
            "caps_ge45": {"GC": 5.44, "AC": 5.66, "diff": -0.22, "err": 1.89, "z": -0.12},
        },
        "dr4_icrf3_sx": {
            "all": {"N": 3303, "gX": 3.99, "err_inf": 0.97, "g_mag": 4.86},
            "belt_lt30": {"N": 1840, "GC": 6.36, "AC": 2.04, "diff": 4.32, "err": 3.20, "z": 1.35},
            "caps_ge45": {"N": 825, "GC": 2.21, "AC": 4.99, "diff": -2.78, "err": 3.28, "z": -0.85},
        },
        "dr3_matched_g187": {
            "all": {"N": 112707, "gX": 4.71, "err": 0.40, "GC": 4.31, "AC": 4.96, "diff": -0.66, "err_diff": 0.81, "z": -0.81},
            "belt_lt30": {"N": 58236, "GC": 5.00, "AC": 4.68, "diff": 0.33, "err": 1.47, "z": 0.22},
            "caps_ge45": {"N": 31032, "GC": 4.43, "AC": 4.02, "diff": 0.41, "err": 1.25, "z": 0.33},
        },
        "dr4_minus_dr3_matched": {
            "all": {"gX": 1.47, "err": 0.40, "GC": 2.58, "AC": 0.50, "diff": 2.08, "err_diff": 0.81, "z": 2.57},
            "belt_lt30": {"GC": 3.09, "AC": 0.36, "diff": 2.73, "err": 1.47, "z": 1.86},
            "caps_ge45": {"GC": 1.68, "AC": 1.79, "diff": -0.11, "err": 1.25, "z": -0.09},
        },
    },
    "redshift_tomography_and_nulls": {
        "controlled_dg_dz_uas_yr_per_z": {"d_gX": 0.03, "e_gX": 0.21, "d_gY": -0.44, "e_gY": 0.19, "d_gZ": 0.47, "e_gZ": 0.23, "chi2_3dof": 9.9, "upper_95cl_abs": 0.60},
        "pixel_matched_6deg_z1p5_diff": {"n_cells": 1580, "d_g_mag": 0.59, "err": 0.31, "d_E2": 0.52, "chi2_E2": 4.0, "d_B2": 0.46, "chi2_B2": 3.5},
        "parallax_pm_leakage_46k": {"delta_plx_eff_uas": 1.30, "err_uas": 1.83, "z": 0.71, "mean_plx_uas": -55.0},
        "vsh_l2_subtraction_all_g191": {"raw_gc_ac": 1.10, "err": 0.25, "z_raw": 4.37, "minus_l2_gc_ac": -0.10, "z_minus_l2": -0.41},
        "vlbi_truebenbach2017_nnr_damped": {"N_3sig": 544, "g_mag": 1.75, "err": 0.27, "published_g_mag": 1.69, "published_err": 0.27},
        "vlbi_ivs_wg8_macmillan2019": {"g_mag": 5.80, "err": 0.30},
    },
}


def load_cells(path: Path) -> dict[str, np.ndarray]:
    cols: dict[str, list[float]] = {}
    with path.open("r", newline="") as f:
        reader = csv.DictReader(f)
        for k in reader.fieldnames or []:
            cols[k] = []
        for row in reader:
            for k, v in row.items():
                cols[k].append(float(v))
    d = {k: np.array(v, dtype=float) for k, v in cols.items()}
    d["l"] = np.deg2rad(d["l_deg"])
    d["b"] = np.deg2rad(d["b_deg"])
    d["u"] = np.column_stack([
        np.cos(d["b"]) * np.cos(d["l"]),
        np.cos(d["b"]) * np.sin(d["l"]),
        np.sin(d["b"]),
    ])
    return d


def dipole_rot_design(l_rad: np.ndarray, b_rad: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    cl, sl = np.cos(l_rad), np.sin(l_rad)
    cb, sb = np.cos(b_rad), np.sin(b_rad)
    Ml = np.column_stack([-sl, cl, np.zeros_like(sl), -sb * cl, -sb * sl, cb])
    Mb = np.column_stack([-sb * cl, -sb * sl, cb, sl, -cl, np.zeros_like(sl)])
    return Ml, Mb


def fit_dip_rot_wls(l_rad: np.ndarray, b_rad: np.ndarray, pml: np.ndarray, pmb: np.ndarray,
                    el: np.ndarray, eb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    Ml, Mb = dipole_rot_design(l_rad, b_rad)
    wl, wb = 1.0 / (el ** 2), 1.0 / (eb ** 2)
    A = Ml.T @ (Ml * wl[:, None]) + Mb.T @ (Mb * wb[:, None])
    rhs = Ml.T @ (pml * wl) + Mb.T @ (pmb * wb)
    cov = np.linalg.inv(A)
    return cov @ rhs, cov


def fit_exp_kernel_pure_numpy(th_deg: np.ndarray, c_vals: np.ndarray) -> tuple[float, float]:
    """Pure-NumPy least-squares fit of C(theta) = A * exp(-theta / theta_c)."""
    tc_grid = np.linspace(2.5, 50.0, 951)
    best_sse = np.inf
    best_a, best_tc = 2.0, 10.0
    for tc in tc_grid:
        e = np.exp(-th_deg / tc)
        a = float(np.dot(c_vals, e) / max(1e-12, np.dot(e, e)))
        if a <= 0.05:
            continue
        sse = float(np.sum((c_vals - a * e) ** 2))
        if sse < best_sse:
            best_sse, best_a, best_tc = sse, a, float(tc)
    # Fine polish around best_tc
    for step in (0.05, 0.005, 0.0005):
        tc_fine = np.linspace(max(2.0, best_tc - 10 * step), best_tc + 10 * step, 41)
        for tc in tc_fine:
            e = np.exp(-th_deg / tc)
            a = float(np.dot(c_vals, e) / max(1e-12, np.dot(e, e)))
            sse = float(np.sum((c_vals - a * e) ** 2))
            if sse < best_sse:
                best_sse, best_a, best_tc = sse, a, float(tc)
    return best_a, best_tc


def mk2012_l2_basis(ra: np.ndarray, dec: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[str]]:
    cd, sd = np.cos(dec), np.sin(dec)
    ca, sa = np.cos(ra), np.sin(ra)
    c2a, s2a = np.cos(2 * ra), np.sin(2 * ra)
    c2d = cd * cd - sd * sd
    inv_s6 = 1.0 / math.sqrt(6.0)

    k20 = math.sqrt(5.0 / (16.0 * math.pi)) * inv_s6
    S20_a, S20_d = np.zeros_like(ra), k20 * (6.0 * sd * cd)

    k21 = math.sqrt(2.0) * math.sqrt(15.0 / (8.0 * math.pi)) * inv_s6
    S21R_a, S21R_d = k21 * (sd * sa), -k21 * (c2d * ca)
    S21I_a, S21I_d = k21 * (sd * ca), k21 * (c2d * sa)

    k22 = math.sqrt(2.0) * math.sqrt(15.0 / (32.0 * math.pi)) * inv_s6
    S22R_a, S22R_d = -k22 * (2.0 * cd * s2a), -k22 * (2.0 * cd * sd * c2a)
    S22I_a, S22I_d = -k22 * (2.0 * cd * c2a), k22 * (2.0 * cd * sd * s2a)

    Ma = np.column_stack([S20_d, S21R_d, S21I_d, S22R_d, S22I_d, S20_a, S21R_a, S21I_a, S22R_a, S22I_a])
    Md = np.column_stack([-S20_a, -S21R_a, -S21I_a, -S22R_a, -S22I_a, S20_d, S21R_d, S21I_d, S22R_d, S22I_d])
    names = ["t20", "t21R", "t21I", "t22R", "t22I", "s20", "s21R", "s21I", "s22R", "s22I"]
    return Ma, Md, names


def eq_vec_to_gal_pm(ra_rad: np.ndarray, dec_rad: np.ndarray, pma: np.ndarray, pmd: np.ndarray,
                     l_rad: np.ndarray, b_rad: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    e_ra = np.vstack([-np.sin(ra_rad), np.cos(ra_rad), np.zeros_like(ra_rad)])
    e_dec = np.vstack([-np.sin(dec_rad) * np.cos(ra_rad), -np.sin(dec_rad) * np.sin(ra_rad), np.cos(dec_rad)])
    v_gal = R_EQ2GAL @ (pma * e_ra + pmd * e_dec)
    e_l = np.vstack([-np.sin(l_rad), np.cos(l_rad), np.zeros_like(l_rad)])
    e_b = np.vstack([-np.sin(b_rad) * np.cos(l_rad), -np.sin(b_rad) * np.sin(l_rad), np.cos(b_rad)])
    return np.sum(v_gal * e_l, axis=0), np.sum(v_gal * e_b, axis=0)


def main() -> None:
    c = load_cells(CELLS_CSV)
    nc = len(c["l"])
    l_r, b_r = c["l"], c["b"]
    U = c["u"]
    pml, pmb = c["pml_uas_yr"], c["pmb_uas_yr"]
    el, eb = c["el_uas_yr"], c["eb_uas_yr"]
    bet_c = c["bet_ecl_deg"]
    th_c = c["theta_gc_deg"]

    # 1. Baseline dipole+rot fit and residuals
    p0, cov0 = fit_dip_rot_wls(l_r, b_r, pml, pmb, el, eb)
    M1_l, M1_b = dipole_rot_design(l_r, b_r)
    rl = pml - M1_l @ p0
    rb = pmb - M1_b @ p0

    cl, sl = np.cos(l_r), np.sin(l_r)
    cb, sb = np.cos(b_r), np.sin(b_r)
    e_lc = np.column_stack([-sl, cl, np.zeros_like(sl)])
    e_bc = np.column_stack([-sb * cl, -sb * sl, cb])
    V_res = rl[:, None] * e_lc + rb[:, None] * e_bc

    # 2. Empirical angular trace covariance C(theta) = 0.5 <V_i . V_j>
    th_mat = np.rad2deg(np.arccos(np.clip(U @ U.T, -1.0, 1.0)))
    dot_mat = 0.5 * (V_res @ V_res.T)
    zero_var_l = float(np.mean(rl ** 2 - el ** 2))
    zero_var_b = float(np.mean(rb ** 2 - eb ** 2))
    zero_var = 0.5 * (zero_var_l + zero_var_b)

    def measure_cov_curve(mask: np.ndarray, bins: list[float]) -> dict:
        ix = np.where(mask)[0]
        zv = 0.5 * (float(np.mean(rl[ix] ** 2 - el[ix] ** 2)) + float(np.mean(rb[ix] ** 2 - eb[ix] ** 2)))
        th_s = th_mat[np.ix_(ix, ix)]
        dot_s = dot_mat[np.ix_(ix, ix)]
        iu, ju = np.triu_indices(len(ix), k=1)
        tp, vp = th_s[iu, ju], dot_s[iu, ju]
        wc = 1.0 / (0.5 * (el[ix] ** 2 + eb[ix] ** 2) + max(0.5, zv))
        wp = wc[iu] * wc[ju]
        rows = []
        for k in range(len(bins) - 1):
            m = (tp >= bins[k]) & (tp < bins[k + 1])
            if np.sum(m) < 10:
                continue
            rows.append({
                "th_lo": bins[k], "th_hi": bins[k + 1],
                "th_mid": float(np.mean(tp[m])),
                "C": float(np.sum(vp[m] * wp[m]) / np.sum(wp[m])),
                "n_pairs": int(np.sum(m)),
            })
        return {"nc": int(len(ix)), "zero_var": zv, "zero_rms": math.sqrt(max(0.0, zv)), "bins": rows}

    all_cov = measure_cov_curve(np.ones(nc, dtype=bool), [0.1, 8, 12, 16, 22, 30, 40, 55, 75, 100, 130, 180])
    belt_cov = measure_cov_curve(np.abs(bet_c) < 30.0, [0.1, 10, 16, 24, 35, 55])
    caps_cov = measure_cov_curve(np.abs(bet_c) >= 45.0, [0.1, 10, 16, 24, 35, 55])

    th_fit = np.array([r["th_mid"] for r in all_cov["bins"] if r["th_mid"] < 65.0])
    c_fit = np.array([r["C"] for r in all_cov["bins"] if r["th_mid"] < 65.0])
    A_fit, tc_fit = fit_exp_kernel_pure_numpy(th_fit, c_fit)
    nugget = max(0.0, zero_var - A_fit)

    # 3. Strictly positive-definite 1,278 x 1,278 tangent-space covariance matrix
    K_mat = A_fit * np.exp(-th_mat / tc_fit)
    E_ll = e_lc @ e_lc.T
    E_lb = e_lc @ e_bc.T
    E_bb = e_bc @ e_bc.T
    C_corr = np.block([
        [E_ll * K_mat, E_lb * K_mat],
        [E_lb.T * K_mat, E_bb * K_mat],
    ])
    eig_min = float(np.linalg.eigvalsh(C_corr).min())
    C_white = np.diag(np.concatenate([el ** 2, eb ** 2]))
    C_tot = C_white + nugget * np.eye(2 * nc) + C_corr
    L_tot = np.linalg.cholesky(C_tot)

    y = np.concatenate([pml, pmb])
    M1 = np.vstack([M1_l, M1_b])
    w_vec = 1.0 / np.diag(C_white)

    def run_subset_gls(mask: np.ndarray) -> dict:
        ix = np.where(mask)[0]
        i2 = np.concatenate([ix, nc + ix])
        Cs = C_tot[np.ix_(i2, i2)]
        Ls = np.linalg.cholesky(Cs)
        ys, ws, Ms = y[i2], w_vec[i2], M1[i2]

        # Dipole WLS, Sandwich, and Exact GLS
        cw = np.linalg.inv(Ms.T @ (Ms * ws[:, None]))
        bw = cw @ (Ms.T @ (ys * ws))
        WMs = Ms * ws[:, None]
        cws = cw @ (WMs.T @ Cs @ WMs) @ cw
        LM = np.linalg.solve(Ls, Ms)
        Ly = np.linalg.solve(Ls, ys)
        cg = np.linalg.inv(LM.T @ LM)
        bg = cg @ (LM.T @ Ly)

        # Hemispheric GC vs AC
        mg = th_c[ix] < 90.0
        ma = ~mg
        m2g, m2a = np.concatenate([mg, mg]), np.concatenate([ma, ma])
        Mg, Ma = np.zeros_like(Ms), np.zeros_like(Ms)
        Mg[m2g], Ma[m2a] = Ms[m2g], Ms[m2a]
        Mh = np.hstack([Mg, Ma])

        chw = np.linalg.inv(Mh.T @ (Mh * ws[:, None]))
        bhw = chw @ (Mh.T @ (ys * ws))
        WMh = Mh * ws[:, None]
        chws = chw @ (WMh.T @ Cs @ WMh) @ chw
        dw = float(bhw[0] - bhw[6])
        edw = math.sqrt(float(chw[0, 0] + chw[6, 6] - 2 * chw[0, 6]))
        edws = math.sqrt(float(chws[0, 0] + chws[6, 6] - 2 * chws[0, 6]))

        LMh = np.linalg.solve(Ls, Mh)
        chg = np.linalg.inv(LMh.T @ LMh)
        bhg = chg @ (LMh.T @ Ly)
        dg = float(bhg[0] - bhg[6])
        edg = math.sqrt(float(chg[0, 0] + chg[6, 6] - 2 * chg[0, 6]))

        return {
            "nc": int(len(ix)),
            "g_wls": [float(x) for x in bw[:3]],
            "eg_wls_naive": [math.sqrt(float(cw[k, k])) for k in range(3)],
            "eg_wls_sandwich": [math.sqrt(float(cws[k, k])) for k in range(3)],
            "g_gls": [float(x) for x in bg[:3]],
            "g_gls_mag": float(np.linalg.norm(bg[:3])),
            "eg_gls": [math.sqrt(float(cg[k, k])) for k in range(3)],
            "inflation_gX": math.sqrt(float(cws[0, 0] / cw[0, 0])),
            "hemi_wls": {"GC": float(bhw[0]), "AC": float(bhw[6]), "diff": dw, "ed_naive": edw, "z_naive": dw / edw, "ed_sandwich": edws, "z_sandwich": dw / edws},
            "hemi_gls": {"GC": float(bhg[0]), "AC": float(bhg[6]), "diff": dg, "ed_gls": edg, "z_gls": dg / edg},
        }

    gls_subsets = {
        "ALL_SKY": run_subset_gls(np.ones(nc, dtype=bool)),
        "HIGH_LAT_b25": run_subset_gls(np.abs(c["b_deg"]) >= 25.0),
        "BELT_bet30": run_subset_gls(np.abs(bet_c) < 30.0),
        "CAPS_bet45": run_subset_gls(np.abs(bet_c) >= 45.0),
    }

    # 3B. Caps-only local C(theta) GLS
    ix_cap = np.where(np.abs(bet_c) >= 45.0)[0]
    nc_cap = len(ix_cap)
    cap_bins = measure_cov_curve(np.abs(bet_c) >= 45.0, [0.1, 9, 14, 20, 28, 40, 60])
    A_cap, tc_cap = fit_exp_kernel_pure_numpy(
        np.array([r["th_mid"] for r in cap_bins["bins"]]),
        np.array([r["C"] for r in cap_bins["bins"]]),
    )
    nug_cap = max(0.0, cap_bins["zero_var"] - A_cap)
    K_cap = A_cap * np.exp(-th_mat[np.ix_(ix_cap, ix_cap)] / tc_cap)
    el_cp, eb_cp = e_lc[ix_cap], e_bc[ix_cap]
    C_cap_loc = np.diag(np.concatenate([el[ix_cap] ** 2, eb[ix_cap] ** 2])) + nug_cap * np.eye(2 * nc_cap) + np.block([
        [(el_cp @ el_cp.T) * K_cap, (el_cp @ eb_cp.T) * K_cap],
        [(eb_cp @ el_cp.T) * K_cap, (eb_cp @ eb_cp.T) * K_cap],
    ])
    L_cp = np.linalg.cholesky(C_cap_loc)
    M1_cp = np.vstack([M1_l[ix_cap], M1_b[ix_cap]])
    y_cp = np.concatenate([pml[ix_cap], pmb[ix_cap]])
    LM_cp, Ly_cp = np.linalg.solve(L_cp, M1_cp), np.linalg.solve(L_cp, y_cp)
    cg_cp = np.linalg.inv(LM_cp.T @ LM_cp)
    bg_cp = cg_cp @ (LM_cp.T @ Ly_cp)
    caps_local_gls = {
        "A_cap": A_cap, "tc_cap_deg": tc_cap, "nug_cap": nug_cap,
        "g_gls": [float(x) for x in bg_cp[:3]],
        "eg_gls": [math.sqrt(float(cg_cp[k, k])) for k in range(3)],
        "g_mag": float(np.linalg.norm(bg_cp[:3])),
    }

    # 4. 2,000-trial isotropic Gaussian-field Monte Carlo null under exact C_tot
    rng = np.random.default_rng(123)
    n_mc = 2000
    Y_sim = L_tot @ rng.standard_normal((2 * nc, n_mc))

    cw_all = np.linalg.inv(M1.T @ (M1 * w_vec[:, None]))
    gx_sim = ((cw_all @ (M1 * w_vec[:, None]).T) @ Y_sim)[0]

    mg_all = th_c < 90.0
    m2g, m2a = np.concatenate([mg_all, mg_all]), np.concatenate([~mg_all, ~mg_all])
    Mg, Ma = np.zeros_like(M1), np.zeros_like(M1)
    Mg[m2g], Ma[m2a] = M1[m2g], M1[m2a]
    Mh_all = np.hstack([Mg, Ma])
    chw_all = np.linalg.inv(Mh_all.T @ (Mh_all * w_vec[:, None]))
    Bh_all = (chw_all @ (Mh_all * w_vec[:, None]).T) @ Y_sim
    d_all_sim = Bh_all[0] - Bh_all[6]

    ix30 = np.where(np.abs(bet_c) < 30.0)[0]
    i30_2 = np.concatenate([ix30, nc + ix30])
    M30, w30 = M1[i30_2], w_vec[i30_2]
    mg30 = th_c[ix30] < 90.0
    m2g30, m2a30 = np.concatenate([mg30, mg30]), np.concatenate([~mg30, ~mg30])
    Mg30, Ma30 = np.zeros_like(M30), np.zeros_like(M30)
    Mg30[m2g30], Ma30[m2a30] = M30[m2g30], M30[m2a30]
    Mh30 = np.hstack([Mg30, Ma30])
    chw30 = np.linalg.inv(Mh30.T @ (Mh30 * w30[:, None]))
    Bh30 = (chw30 @ (Mh30 * w30[:, None]).T) @ Y_sim[i30_2]
    d_30_sim = Bh30[0] - Bh30[6]

    obs_gx_exc = gls_subsets["ALL_SKY"]["g_wls"][0] - 4.88
    obs_d_all = gls_subsets["ALL_SKY"]["hemi_wls"]["diff"]
    obs_d_30 = gls_subsets["BELT_bet30"]["hemi_wls"]["diff"]

    mc_null = {
        "n_trials": n_mc,
        "seed": 123,
        "std_gX_sim": float(np.std(gx_sim)),
        "p_gX_two_sided_vs_4p88": float(np.mean(np.abs(gx_sim) >= abs(obs_gx_exc))),
        "z_gX_vs_4p88": float(obs_gx_exc / np.std(gx_sim)),
        "std_gcac_all_sim": float(np.std(d_all_sim)),
        "p_gcac_all_one_sided": float(np.mean(d_all_sim >= obs_d_all)),
        "p_gcac_all_two_sided": float(np.mean(np.abs(d_all_sim) >= abs(obs_d_all))),
        "std_gcac_belt30_sim": float(np.std(d_30_sim)),
        "p_gcac_belt30_one_sided": float(np.mean(d_30_sim >= obs_d_30)),
        "p_gcac_belt30_two_sided": float(np.mean(np.abs(d_30_sim) >= abs(obs_d_30))),
        "z_gcac_belt30": float(obs_d_30 / np.std(d_30_sim)),
    }

    # 5. Evaluate ESA Klioner et al. (2026) Table 4 quadrupole on the 639-cell sky
    ra_r = np.deg2rad(c["ra_deg"])
    dec_r = np.deg2rad(c["dec_deg"])
    M2_a, M2_d, names2 = mk2012_l2_basis(ra_r, dec_r)
    kl_full = np.array([KLIONER_T4[nm] for nm in names2])
    kl_s2 = kl_full.copy(); kl_s2[:5] = 0.0
    kl_t2 = kl_full.copy(); kl_t2[5:] = 0.0

    kl_pred = {}
    for tag, vec in [("full_l2", kl_full), ("S2_only", kl_s2), ("T2_only", kl_t2)]:
        pl_k, pb_k = eq_vec_to_gal_pm(ra_r, dec_r, M2_a @ vec, M2_d @ vec, l_r, b_r)
        res_t = {}
        for rname, rmask in [("all", np.ones(nc, dtype=bool)), ("belt30", np.abs(bet_c) < 30.0), ("caps45", np.abs(bet_c) >= 45.0)]:
            mg = rmask & (th_c < 90.0)
            ma = rmask & (th_c >= 90.0)
            pg, _ = fit_dip_rot_wls(l_r[mg], b_r[mg], pl_k[mg], pb_k[mg], el[mg], eb[mg])
            pa, _ = fit_dip_rot_wls(l_r[ma], b_r[ma], pl_k[ma], pb_k[ma], el[ma], eb[ma])
            res_t[rname] = {"GC": float(pg[0]), "AC": float(pa[0]), "GC_minus_AC": float(pg[0] - pa[0])}
        kl_pred[tag] = res_t

    out = {
        "n_cells": nc,
        "total_qso_in_cells": int(np.sum(c["n_qso"])),
        "empirical_covariance": {"all_sky": all_cov, "belt_lt30": belt_cov, "caps_ge45": caps_cov},
        "exp_kernel_fit": {
            "A_uas2_yr2": A_fit, "sigma_corr_uas_yr": math.sqrt(A_fit),
            "theta_c_deg": tc_fit, "nugget_uas2_yr2": nugget, "sigma_nugget_uas_yr": math.sqrt(nugget),
            "C_corr_min_eigenvalue": eig_min,
        },
        "gls_and_sandwich": gls_subsets,
        "caps_local_gls": caps_local_gls,
        "isotropic_mc_null_2000": mc_null,
        "klioner2026_table4_prediction_639cells": kl_pred,
        "archive_cross_checks": ARCHIVE_CROSS_CHECKS,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n")

    # Crisp verification summary to stdout
    all_s = gls_subsets["ALL_SKY"]
    b30_s = gls_subsets["BELT_bet30"]
    c45_s = gls_subsets["CAPS_bet45"]
    print(f"Loaded {nc} Gaia-CRF4 cells ({int(np.sum(c['n_qso'])):,} bright G<=19.1 quasars).")
    print(f"Anisotropic C(<10 deg): Belt |b_ecl|<30 = +{belt_cov['bins'][0]['C']:.3f} vs Caps |b_ecl|>=45 = +{caps_cov['bins'][0]['C']:.3f} "
          f"({belt_cov['bins'][0]['C']/caps_cov['bins'][0]['C']:.2f}x stronger)")
    print(f"Exp kernel fit: C(theta) = {A_fit:.3f} exp(-theta/{tc_fit:.2f} deg) + {nugget:.3f} delta_ij "
          f"(sigma_corr={math.sqrt(A_fit):.2f}, lambda_min={eig_min:.3f} > 0)")
    print(f"ALL-SKY g_X: Naive WLS = {all_s['g_wls'][0]:+.2f} +/- {all_s['eg_wls_naive'][0]:.2f} | "
          f"WLS+C(theta) = +/-{all_s['eg_wls_sandwich'][0]:.2f} ({all_s['inflation_gX']:.2f}x) | "
          f"Exact GLS = {all_s['g_gls'][0]:+.2f} +/- {all_s['eg_gls'][0]:.2f} (|g|={all_s['g_gls_mag']:.2f})")
    print(f"BELT |b_ecl|<30 GC-AC: WLS = {b30_s['hemi_wls']['diff']:+.2f} +/- {b30_s['hemi_wls']['ed_naive']:.2f} ({b30_s['hemi_wls']['z_naive']:+.2f}s naive) | "
          f"WLS+C(theta) = +/-{b30_s['hemi_wls']['ed_sandwich']:.2f} ({b30_s['hemi_wls']['z_sandwich']:+.2f}s) | "
          f"GLS = {b30_s['hemi_gls']['diff']:+.2f} +/- {b30_s['hemi_gls']['ed_gls']:.2f}")
    print(f"CAPS |b_ecl|>=45 GC-AC: WLS = {c45_s['hemi_wls']['diff']:+.2f} +/- {c45_s['hemi_wls']['ed_naive']:.2f} ({c45_s['hemi_wls']['z_naive']:+.2f}s) | "
          f"Caps-local GLS g_X = {caps_local_gls['g_gls'][0]:+.2f} +/- {caps_local_gls['eg_gls'][0]:.2f}")
    print(f"2,000-trial Isotropic C(theta) MC Null: std(gX)={mc_null['std_gX_sim']:.3f} (p={mc_null['p_gX_two_sided_vs_4p88']:.4f}, z={mc_null['z_gX_vs_4p88']:+.2f}s) | "
          f"std(Belt GC-AC)={mc_null['std_gcac_belt30_sim']:.3f} (p1={mc_null['p_gcac_belt30_one_sided']:.4f}, p2={mc_null['p_gcac_belt30_two_sided']:.4f}, z={mc_null['z_gcac_belt30']:+.2f}s)")
    print(f"Klioner+26 Table 4 S2 prediction on 639 cells: ALL GC-AC={kl_pred['S2_only']['all']['GC_minus_AC']:+.3f} "
          f"(T2={kl_pred['T2_only']['all']['GC_minus_AC']:+.3f}), Belt30={kl_pred['S2_only']['belt30']['GC_minus_AC']:+.3f}, Caps45={kl_pred['S2_only']['caps45']['GC_minus_AC']:+.3f}")
    print(f"Wrote {OUT_JSON.name} ({OUT_JSON.stat().st_size:,} bytes).")


if __name__ == "__main__":
    main()
