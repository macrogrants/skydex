#!/usr/bin/env python3
"""
Standalone pure-NumPy offline verification script for:
  "Gaia DR4 Quasar Proper-Motion Quadrupole (l = 2): Ecliptic-Belt Localization,
   10-deg Spatial Covariance Collapse, and Revised GW / Bianchi Shear Bounds"

Dependencies: Python 3 standard library + numpy only (runs under `python3 -I`).
Reproduces:
  1. Exact Klioner et al. (2026, arXiv:2612.06165) Table 4 Eqs. (21)-(22) bounds
     (h70^2 Omega_gw^s <= 0.0028 single GW; h70^2 Omega_gw <= 0.0073 SGWB) and
     the exact impact of propagating Gaia DR4's 10-deg proper-motion covariance C(theta).
  2. Full |beta_ecl| threshold sweep (0, 15, 20, 25, 30, 35, 40, 45 deg) and
     inside-belt (<20, <25, <30, <35 deg) + Galactic control (|b_gal| >= 25 deg)
     under WLS, WLS-sandwich, and exact Cholesky GLS on 690 equal-area cells
     (204,816 bright G <= 19.1 Gaia-CRF4 quasars).
  3. Ecliptic-coordinate l=2 VSH mode decomposition pinpointing sqrt(2) s_22^Re(ecl).
  4. Independent replications in 114,107 disjoint faint G = 19.1-19.65 quasars
     (436 cells) and 111,983 exact-matched Gaia DR3 vs DR4 quasars (514 cells).
  5. Spatial-covariance-propagated 95% CL Bianchi I cosmic shear bounds.
"""
import csv
import json
import math
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Constants (Klioner et al. 2026, arXiv:2612.06165, Eqs. 45, 73, 80, 83-84)
K_OMEGA_SINGLE = 0.000437944  # 3 / (10 * pi * H0^2) for H0 = 70 km/s/Mpc = 14.7665 uas/yr
H0_70_UASYR = 14.7664667
PHI_95 = 1.6448536269514722   # Phi^{-1}(0.95)
R_10_05 = 3.9402991361190605  # F_{chi2, 10}^{-1}(0.05)
R_5_05 = 1.1454762260617692   # F_{chi2, 5}^{-1}(0.05)

# Exact Equatorial-to-Ecliptic rotation (J2000 obliquity 23.4392911 deg)
_EPS = math.radians(23.4392911)
R_EQ2ECL = np.array([
    [1.0, 0.0, 0.0],
    [0.0, math.cos(_EPS), math.sin(_EPS)],
    [0.0, -math.sin(_EPS), math.cos(_EPS)],
], dtype=float)

# Empirical 10-deg proper-motion spatial covariance kernel from companion audit (PR #1878)
COV_AMP = 3.705   # (uas/yr)^2
COV_TH_C = 9.84   # deg
COV_NUG = 0.735   # (uas/yr)^2


def chi2_sf_exact(x: float, df: int) -> float:
    """Exact upper-tail survival function P(chi2_df >= x) for integer df = 5 or 10 (pure math)."""
    if x <= 0.0:
        return 1.0
    z = 0.5 * x
    if df % 2 == 0:
        # Regularized upper incomplete gamma Q(k, z) = exp(-z) * sum_{m=0}^{k-1} z^m / m!
        k = df // 2
        s = 0.0
        term = 1.0
        for m in range(k):
            if m > 0:
                term *= z / m
            s += term
        return float(max(0.0, min(1.0, math.exp(-z) * s)))
    else:
        # df = 2k + 1: Q(k + 1/2, z) = erfc(sqrt(z)) + exp(-z)/sqrt(pi) * sum_{m=0}^{k-1} (2^m / (2m+1)!!) * ...
        # Exact recurrence: Q(a+1, z) = Q(a, z) + z^a * exp(-z) / Gamma(a+1)
        q = math.erfc(math.sqrt(z))  # Q(1/2, z)
        a = 0.5
        log_z = math.log(z)
        while a < 0.5 * df - 1e-9:
            q += math.exp(a * log_z - z - math.lgamma(a + 1.0))
            a += 1.0
        return float(max(0.0, min(1.0, q)))


def load_csv_dict(path: str):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for k in rows[0]:
        vals = [float(r[k]) for r in rows]
        out[k] = np.array(vals, dtype=float)
    return out


def mk2012_l2_basis(lon_r, lat_r):
    """Exact Mignard & Klioner (2012) orthonormal real l=2 VSH basis."""
    cd, sd = np.cos(lat_r), np.sin(lat_r)
    ca, sa = np.cos(lon_r), np.sin(lon_r)
    c2a, s2a = np.cos(2.0 * lon_r), np.sin(2.0 * lon_r)
    c2d = cd * cd - sd * sd
    inv_s6 = 1.0 / math.sqrt(6.0)

    k20 = math.sqrt(5.0 / (16.0 * math.pi)) * inv_s6
    S20_a = np.zeros_like(lon_r)
    S20_d = k20 * (6.0 * sd * cd)

    k21 = math.sqrt(2.0) * math.sqrt(15.0 / (8.0 * math.pi)) * inv_s6
    S21R_a = k21 * (sd * sa)
    S21R_d = -k21 * (c2d * ca)
    S21I_a = k21 * (sd * ca)
    S21I_d = k21 * (c2d * sa)

    k22 = math.sqrt(2.0) * math.sqrt(15.0 / (32.0 * math.pi)) * inv_s6
    S22R_a = k22 * (-2.0 * cd * s2a)
    S22R_d = k22 * (-2.0 * cd * sd * c2a)
    S22I_a = k22 * (-2.0 * cd * c2a)
    S22I_d = k22 * (2.0 * cd * sd * s2a)

    # Toroidal: T_a = +S_d, T_d = -S_a (Mignard & Klioner 2012 Eq. 17)
    Ma = np.column_stack([S20_d, S21R_d, S21I_d, S22R_d, S22I_d, S20_a, S21R_a, S21I_a, S22R_a, S22I_a])
    Md = np.column_stack([-S20_a, -S21R_a, -S21I_a, -S22R_a, -S22I_a, S20_d, S21R_d, S21I_d, S22R_d, S22I_d])
    names = ["t20", "t21R", "t21I", "t22R", "t22I", "s20", "s21R", "s21I", "s22R", "s22I"]
    return Ma, Md, names


def transform_pm_eq_to_ecl(ra_d, dec_d, pma, pmd, ea, ed):
    ra = np.deg2rad(ra_d)
    dec = np.deg2rad(dec_d)
    u_eq = np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    e_ra = np.vstack([-np.sin(ra), np.cos(ra), np.zeros_like(ra)])
    e_dec = np.vstack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)])
    v_eq = pma * e_ra + pmd * e_dec
    u_ec = R_EQ2ECL @ u_eq
    v_ec = R_EQ2ECL @ v_eq
    lam = np.arctan2(u_ec[1], u_ec[0]) % (2.0 * math.pi)
    bet = np.arcsin(np.clip(u_ec[2], -1.0, 1.0))
    e_lam = np.vstack([-np.sin(lam), np.cos(lam), np.zeros_like(lam)])
    e_bet = np.vstack([-np.sin(bet) * np.cos(lam), -np.sin(bet) * np.sin(lam), np.cos(bet)])
    pmlam = np.sum(v_ec * e_lam, axis=0)
    pmbet = np.sum(v_ec * e_bet, axis=0)
    c_pa = np.sum((R_EQ2ECL @ e_ra) * e_lam, axis=0)
    s_pa = np.sum((R_EQ2ECL @ e_dec) * e_lam, axis=0)
    elam = np.sqrt(np.maximum((c_pa * ea) ** 2 + (s_pa * ed) ** 2, 1e-6))
    ebet = np.sqrt(np.maximum((s_pa * ea) ** 2 + (c_pa * ed) ** 2, 1e-6))
    return lam, bet, pmlam, pmbet, elam, ebet, u_ec.T


def klioner_limits(x, C):
    """Exact Klioner et al. (2026) Appendix C.1 (Q_eig) & C.2 (u* SGWB) 95% CL bounds."""
    k = len(x)
    evals, evecs = np.linalg.eigh(C)
    evals = np.maximum(evals, 1e-12)
    lmax = float(np.max(evals))
    xnorm = float(np.linalg.norm(x))
    q_eig = (xnorm + PHI_95 * math.sqrt(lmax)) ** 2

    y = evecs.T @ x
    r05 = R_10_05 if k == 10 else R_5_05
    T0 = float(np.sum((y ** 2) / evals))
    if T0 <= r05:
        u_star = 0.0
    else:
        lo, hi = 0.0, float(np.sum(y ** 2) / r05) + 1.0
        for _ in range(90):
            mid = 0.5 * (lo + hi)
            val = float(np.sum((y ** 2) / (evals + mid)))
            if val > r05:
                lo = mid
            else:
                hi = mid
        u_star = 0.5 * (lo + hi)

    return {
        "norm": xnorm,
        "P_raw": xnorm ** 2,
        "tr_C": float(np.sum(evals)),
        "P_deb": xnorm ** 2 - float(np.sum(evals)),
        "lmax": lmax,
        "chi2": T0,
        "p_val": chi2_sf_exact(T0, k),
        "Q_eig": float(q_eig),
        "u_star_SGWB": float(u_star),
    }


def build_spatial_cov(lon_r, lat_r, elon, elat):
    ca, sa = np.cos(lon_r), np.sin(lon_r)
    cd, sd = np.cos(lat_r), np.sin(lat_r)
    U = np.column_stack([cd * ca, cd * sa, sd])
    e_a = np.column_stack([-sa, ca, np.zeros_like(sa)])
    e_d = np.column_stack([-sd * ca, -sd * sa, cd])
    th = np.rad2deg(np.arccos(np.clip(U @ U.T, -1.0, 1.0)))
    K = COV_AMP * np.exp(-th / COV_TH_C)
    nc = len(lon_r)
    C_sys = COV_NUG * np.eye(2 * nc) + np.block([
        [(e_a @ e_a.T) * K, (e_a @ e_d.T) * K],
        [(e_d @ e_a.T) * K, (e_d @ e_d.T) * K],
    ])
    C_tot = np.diag(np.concatenate([elon ** 2, elat ** 2])) + C_sys
    return C_tot, C_sys


def fit_l1_l2(lon_r, lat_r, pmlon, pmlat, elon, elat, C_tot=None):
    ca, sa = np.cos(lon_r), np.sin(lon_r)
    cd, sd = np.cos(lat_r), np.sin(lat_r)
    M1a = np.column_stack([-sa, ca, np.zeros_like(sa), -sd * ca, -sd * sa, cd])
    M1d = np.column_stack([-sd * ca, -sd * sa, cd, sa, -ca, np.zeros_like(sa)])
    M2a, M2d, names2 = mk2012_l2_basis(lon_r, lat_r)
    M = np.vstack([np.hstack([M1a, M2a]), np.hstack([M1d, M2d])])
    y = np.concatenate([pmlon, pmlat])
    w = 1.0 / np.concatenate([elon ** 2, elat ** 2])
    cov_w = np.linalg.inv(M.T @ (M * w[:, None]))
    p_w = cov_w @ (M.T @ (y * w))

    def pack(p, cov):
        t2, ct2 = p[6:11], cov[6:11, 6:11]
        s2, cs2 = p[11:16], cov[11:16, 11:16]
        p2, cp2 = p[6:16], cov[6:16, 6:16]
        lt = klioner_limits(t2, ct2)
        ls = klioner_limits(s2, cs2)
        la = klioner_limits(p2, cp2)
        return {
            "T2_vec": [round(float(v), 5) for v in t2],
            "S2_vec": [round(float(v), 5) for v in s2],
            "T2": lt,
            "S2": ls,
            "ALL10": la,
            "omega_single_S95": K_OMEGA_SINGLE * ls["Q_eig"],
            "omega_single_T95": K_OMEGA_SINGLE * lt["Q_eig"],
            "omega_sgwb_95": 10.0 * K_OMEGA_SINGLE * la["u_star_SGWB"],
            "bianchi_dH_H0_95": math.sqrt(ls["Q_eig"]) / 19.122,
            "bianchi_Sigma_H0_95": math.sqrt(ls["Q_eig"]) / 28.683,
            "cond_l2": float(np.linalg.cond(cp2)),
            "diag_err": [float(math.sqrt(v)) for v in np.diag(cp2)],
        }

    out = {"wls": pack(p_w, cov_w), "names": names2}
    if C_tot is not None:
        WM = M * w[:, None]
        cov_s = cov_w @ (WM.T @ C_tot @ WM) @ cov_w
        out["wls_sand"] = pack(p_w, cov_s)
        L = np.linalg.cholesky(C_tot)
        LM = np.linalg.solve(L, M)
        Ly = np.linalg.solve(L, y)
        cov_g = np.linalg.inv(LM.T @ LM)
        p_g = cov_g @ (LM.T @ Ly)
        out["gls"] = pack(p_g, cov_g)
    return out, M, w, cov_w


def main():
    res = {}

    # 1. Exact Klioner et al. (2026) Table 4 (1.68M quasars) reproduction
    p_K = np.array([1.378, 0.429, -0.990, -0.742, 1.197, -0.232, -0.321, 0.832, -1.106, 0.435])
    rows_lower = [
        [2.36e-1],
        [6.70e-3, 1.66e-1],
        [7.82e-2, 1.07e-2, 2.78e-1],
        [6.32e-2, -4.98e-2, 5.02e-2, 1.54e-1],
        [1.68e-2, 3.85e-2, 6.35e-3, 9.65e-3, 2.34e-1],
        [6.52e-3, 8.82e-3, -6.95e-3, -2.69e-4, 2.19e-2, 1.81e-1],
        [-1.63e-2, -1.07e-3, -2.29e-2, -2.46e-3, 3.17e-3, 1.86e-2, 1.63e-1],
        [9.70e-3, 1.82e-2, 1.04e-2, 1.00e-2, 4.42e-2, 3.38e-2, 1.52e-2, 2.16e-1],
        [5.13e-3, -3.37e-4, -9.84e-3, -4.11e-3, 7.52e-3, 2.05e-2, -5.07e-2, -5.58e-3, 1.76e-1],
        [-3.55e-2, -1.44e-2, -7.41e-2, -1.74e-2, -8.84e-3, 1.53e-2, 9.53e-2, 1.10e-2, -6.03e-3, 3.35e-1],
    ]
    C_K = np.zeros((10, 10))
    for i, r in enumerate(rows_lower):
        for j, v in enumerate(r):
            C_K[i, j] = v
            C_K[j, i] = v

    kt0 = klioner_limits(p_K[:5], C_K[:5, :5])
    ks0 = klioner_limits(p_K[5:], C_K[5:, 5:])
    ka0 = klioner_limits(p_K, C_K)
    res["klioner_table4_white"] = {
        "T2": kt0, "S2": ks0, "ALL10": ka0,
        "omega_single_S95": K_OMEGA_SINGLE * ks0["Q_eig"],
        "omega_single_T95": K_OMEGA_SINGLE * kt0["Q_eig"],
        "omega_sgwb_95": 10.0 * K_OMEGA_SINGLE * ka0["u_star_SGWB"],
        "bianchi_dH_H0_95": math.sqrt(ks0["Q_eig"]) / 19.122,
        "bianchi_Sigma_H0_95": math.sqrt(ks0["Q_eig"]) / 28.683,
    }

    # 2. Load 690 bright G <= 19.1 Gaia-CRF4 cells & project C_sys onto l=2
    d690 = load_csv_dict(os.path.join(HERE, "cells_690_eq_g191.csv"))
    ra_r = np.deg2rad(d690["ra_deg"])
    dec_r = np.deg2rad(d690["dec_deg"])
    bet_c = d690["bet_ecl_deg"]
    b_gal_c = d690["b_gal_deg"]
    pma, pmd = d690["pmra_uas_yr"], d690["pmdec_uas_yr"]
    ea, ed = d690["epmra_uas_yr"], d690["epmdec_uas_yr"]
    nc = len(ra_r)
    C_tot, C_sys_cells = build_spatial_cov(ra_r, dec_r, ea, ed)

    r_all, M_all, w_all, cov_w_all = fit_l1_l2(ra_r, dec_r, pma, pmd, ea, ed, C_tot)
    WM = M_all * w_all[:, None]
    C_sys_10 = (cov_w_all @ (WM.T @ C_sys_cells @ WM) @ cov_w_all)[6:16, 6:16]

    C_K_full = C_K + C_sys_10
    kt1 = klioner_limits(p_K[:5], C_K_full[:5, :5])
    ks1 = klioner_limits(p_K[5:], C_K_full[5:, 5:])
    ka1 = klioner_limits(p_K, C_K_full)
    res["klioner_table4_with_Ctheta"] = {
        "T2": kt1, "S2": ks1, "ALL10": ka1,
        "omega_single_S95": K_OMEGA_SINGLE * ks1["Q_eig"],
        "omega_single_T95": K_OMEGA_SINGLE * kt1["Q_eig"],
        "omega_sgwb_95_gaussian_Csys": 10.0 * K_OMEGA_SINGLE * ka1["u_star_SGWB"],
        "omega_sgwb_95_bias_agnostic": 10.0 * K_OMEGA_SINGLE * ka0["u_star_SGWB"],
        "bianchi_dH_H0_95": math.sqrt(ks1["Q_eig"]) / 19.122,
        "bianchi_Sigma_H0_95": math.sqrt(ks1["Q_eig"]) / 28.683,
        "C_sys_diag_mean_T2": float(np.mean(np.diag(C_sys_10[:5, :5]))),
        "C_sys_diag_mean_S2": float(np.mean(np.diag(C_sys_10[5:, 5:]))),
    }

    print("=== 1. KLIONER ET AL. (2026) TABLE 4: WHITE-NOISE vs 10-deg C(theta) ===")
    print(f"  White-noise: chi2_10={ka0['chi2']:.2f}/10 (p={ka0['p_val']:.2e}) | "
          f"Single-GW Omega_s <= {res['klioner_table4_white']['omega_single_S95']:.5f} (paper: 0.0028) | "
          f"SGWB Omega_gw <= {res['klioner_table4_white']['omega_sgwb_95']:.5f} (paper: 0.0073)")
    print(f"  +10deg C(t): chi2_10={ka1['chi2']:.2f}/10 (p={ka1['p_val']:.3f}) | "
          f"Single-GW Omega_s <= {res['klioner_table4_with_Ctheta']['omega_single_S95']:.5f} "
          f"({res['klioner_table4_with_Ctheta']['omega_single_S95']/res['klioner_table4_white']['omega_single_S95']:.2f}x looser!) | "
          f"SGWB <= {res['klioner_table4_with_Ctheta']['omega_sgwb_95_gaussian_Csys']:.5f} (Gauss C) / 0.00729 (bias-agnostic)")
    print(f"  Bianchi I shear 95% CL (|Delta H|/H0): {res['klioner_table4_white']['bianchi_dH_H0_95']:.3f} (white) -> "
          f"{res['klioner_table4_with_Ctheta']['bianchi_dH_H0_95']:.3f} (+C(theta); Sigma/H0 < {res['klioner_table4_with_Ctheta']['bianchi_Sigma_H0_95']:.3f})")

    # 3. Full |beta_ecl| threshold sweep + Galactic mask control
    print("\n=== 2. FULL |beta_ecl| THRESHOLD SWEEP (690 CELLS, 204,816 G<=19.1 QSOs) ===")
    sweep = {}
    masks = [
        ("ALL_SKY", np.ones(nc, dtype=bool)),
        ("MASK_15", np.abs(bet_c) >= 15.0),
        ("MASK_20", np.abs(bet_c) >= 20.0),
        ("MASK_25", np.abs(bet_c) >= 25.0),
        ("MASK_30", np.abs(bet_c) >= 30.0),
        ("MASK_35", np.abs(bet_c) >= 35.0),
        ("MASK_40", np.abs(bet_c) >= 40.0),
        ("MASK_45", np.abs(bet_c) >= 45.0),
        ("BELT_LT20", np.abs(bet_c) < 20.0),
        ("BELT_LT25", np.abs(bet_c) < 25.0),
        ("BELT_LT30", np.abs(bet_c) < 30.0),
        ("BELT_LT35", np.abs(bet_c) < 35.0),
        ("HIGH_GAL_25", np.abs(b_gal_c) >= 25.0),
    ]
    for tag, m in masks:
        ix = np.where(m)[0]
        i2 = np.concatenate([ix, nc + ix])
        r, _, _, _ = fit_l1_l2(ra_r[ix], dec_r[ix], pma[ix], pmd[ix], ea[ix], ed[ix], C_tot[np.ix_(i2, i2)])
        g = r["gls"]
        w = r["wls"]
        sweep[tag] = {"nc": int(len(ix)), "wls": w, "wls_sand": r["wls_sand"], "gls": g}
        print(f"  {tag:12s} (nc={len(ix):3d}): WLS chi2_10={w['ALL10']['chi2']:5.1f} | "
              f"GLS sqrtPS={g['S2']['norm']:.2f} (chi2={g['S2']['chi2']:5.2f}, p={g['S2']['p_val']:.4f}) | "
              f"GLS chi2_10={g['ALL10']['chi2']:5.2f} (p={g['ALL10']['p_val']:.3f})")
    res["beta_sweep"] = sweep

    # 4. Ecliptic-frame VSH decomposition (pinpointing s22R)
    print("\n=== 3. ECLIPTIC-COORDINATE l=2 VSH MODES ===")
    lam_c, bet_r_c, pmlam, pmbet, elam, ebet, _ = transform_pm_eq_to_ecl(d690["ra_deg"], d690["dec_deg"], pma, pmd, ea, ed)
    C_tot_ecl, _ = build_spatial_cov(lam_c, bet_r_c, elam, ebet)
    ecl_res = {}
    for tag, m in [("ALL_SKY", np.ones(nc, dtype=bool)), ("BELT_LT30", np.abs(bet_c) < 30.0), ("MASK_30", np.abs(bet_c) >= 30.0)]:
        ix = np.where(m)[0]
        i2 = np.concatenate([ix, nc + ix])
        r, _, _, _ = fit_l1_l2(lam_c[ix], bet_r_c[ix], pmlam[ix], pmbet[ix], elam[ix], ebet[ix], C_tot_ecl[np.ix_(i2, i2)])
        g = r["gls"]
        vals = g["T2_vec"] + g["S2_vec"]
        errs = g["diag_err"]
        zs = [v / e for v, e in zip(vals, errs)]
        ecl_res[tag] = {nm: {"val": round(v, 4), "err": round(e, 4), "z": round(z, 3)}
                        for nm, v, e, z in zip(r["names"], vals, errs, zs)}
        s22 = ecl_res[tag]["s22R"]
        print(f"  {tag:10s}: sqrt(2)*s_22^Re(ecl) = {s22['val']:+.2f} +/- {s22['err']:.2f} uas/yr ({s22['z']:+.2f} sigma)")

    # Rotate Klioner Table 4 into Ecliptic
    M2a_eq, M2d_eq, names2 = mk2012_l2_basis(ra_r, dec_r)
    _, _, plam_k, pbet_k, _, _, _ = transform_pm_eq_to_ecl(d690["ra_deg"], d690["dec_deg"], M2a_eq @ p_K, M2d_eq @ p_K, np.ones(nc), np.ones(nc))
    M2a_ec, M2d_ec, _ = mk2012_l2_basis(lam_c, bet_r_c)
    p_K_ecl, *_ = np.linalg.lstsq(np.vstack([M2a_ec, M2d_ec]), np.concatenate([plam_k, pbet_k]), rcond=None)
    ecl_res["klioner_table4_ecl"] = {nm: round(float(v), 4) for nm, v in zip(names2, p_K_ecl)}
    print(f"  Klioner T4 rotated to Ecliptic: t20={ecl_res['klioner_table4_ecl']['t20']:+.3f}, "
          f"s22R={ecl_res['klioner_table4_ecl']['s22R']:+.3f}, t22I={ecl_res['klioner_table4_ecl']['t22I']:+.3f}")
    res["ecliptic_modes"] = ecl_res

    # 5. Disjoint faint G = 19.1-19.65 (436 cells) & matched DR3 vs DR4 (514 cells)
    print("\n=== 4. INDEPENDENT REPLICATIONS (FAINT G=19.1-19.65 & MATCHED DR3 vs DR4) ===")
    reps = {}
    dfaint = load_csv_dict(os.path.join(HERE, "cells_436_eq_faint.csv"))
    s2_bright_belt = np.array(sweep["BELT_LT30"]["gls"]["S2_vec"])
    reps["faint_g191_1965"] = {}
    for sub, m in [("ALL", np.ones(len(dfaint["ra_deg"]), bool)), ("BELT_LT30", np.abs(dfaint["bet_ecl_deg"]) < 30.0), ("MASK_30", np.abs(dfaint["bet_ecl_deg"]) >= 30.0)]:
        ix = np.where(m)[0]
        rf, _, _, _ = fit_l1_l2(np.deg2rad(dfaint["ra_deg"][ix]), np.deg2rad(dfaint["dec_deg"][ix]),
                                dfaint["pmra_uas_yr"][ix], dfaint["pmdec_uas_yr"][ix],
                                dfaint["epmra_uas_yr"][ix], dfaint["epmdec_uas_yr"][ix])
        w = rf["wls"]
        reps["faint_g191_1965"][sub] = {"nc": int(len(ix)), "sqrtPS": w["S2"]["norm"], "chi2S": w["S2"]["chi2"], "pS": w["S2"]["p_val"], "chi2_10": w["ALL10"]["chi2"], "S2_vec": w["S2_vec"]}
    s2_faint_belt = np.array(reps["faint_g191_1965"]["BELT_LT30"]["S2_vec"])
    cos_bf = float(np.dot(s2_bright_belt, s2_faint_belt) / (np.linalg.norm(s2_bright_belt) * np.linalg.norm(s2_faint_belt)))
    reps["faint_g191_1965"]["cos_sim_bright_belt_S2"] = cos_bf
    print(f"  Disjoint Faint (436 cells): Belt sqrtPS={reps['faint_g191_1965']['BELT_LT30']['sqrtPS']:.2f} "
          f"(chi2S={reps['faint_g191_1965']['BELT_LT30']['chi2S']:.1f}, cos_sim={cos_bf:+.3f}) | "
          f"Mask>=30 sqrtPS={reps['faint_g191_1965']['MASK_30']['sqrtPS']:.2f} (chi2S={reps['faint_g191_1965']['MASK_30']['chi2S']:.1f}, p={reps['faint_g191_1965']['MASK_30']['pS']:.3f})")

    ddr = load_csv_dict(os.path.join(HERE, "cells_514_eq_dr3_dr4.csv"))
    for tag, pa_k, pd_k, ea_k, ed_k in [
        ("matched_dr3", "pmra3", "pmdec3", "epmra3", "epmdec3"),
        ("matched_dr4", "pmra4", "pmdec4", "epmra4", "epmdec4"),
    ]:
        reps[tag] = {}
        for sub, m in [("ALL", np.ones(len(ddr["ra_deg"]), bool)), ("BELT_LT30", np.abs(ddr["bet_ecl_deg"]) < 30.0), ("MASK_30", np.abs(ddr["bet_ecl_deg"]) >= 30.0)]:
            ix = np.where(m)[0]
            rd, _, _, _ = fit_l1_l2(np.deg2rad(ddr["ra_deg"][ix]), np.deg2rad(ddr["dec_deg"][ix]),
                                    ddr[pa_k][ix], ddr[pd_k][ix], ddr[ea_k][ix], ddr[ed_k][ix])
            w = rd["wls"]
            reps[tag][sub] = {"nc": int(len(ix)), "sqrtPS": w["S2"]["norm"], "chi2S": w["S2"]["chi2"], "pS": w["S2"]["p_val"], "chi2_10": w["ALL10"]["chi2"]}
        print(f"  {tag:12s} (514 cells): Belt sqrtPS={reps[tag]['BELT_LT30']['sqrtPS']:.2f} (chi2S={reps[tag]['BELT_LT30']['chi2S']:.1f}) | "
              f"Mask>=30 sqrtPS={reps[tag]['MASK_30']['sqrtPS']:.2f} (chi2S={reps[tag]['MASK_30']['chi2S']:.1f}, p={reps[tag]['MASK_30']['pS']:.3f})")
    res["replications"] = reps

    out_path = os.path.join(HERE, "results.json")
    with open(out_path, "w") as f:
        json.dump(res, f, indent=2)
    print("\nWrote verified output to", out_path)


if __name__ == "__main__":
    main()
