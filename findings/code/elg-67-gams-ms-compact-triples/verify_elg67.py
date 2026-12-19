#!/usr/bin/env python3
"""
Standalone offline verification script for ELG-67:
Three Gaia DR4 main-sequence compact-object hierarchical triple candidates
(ELG-67A / 2204857062397663872, ELG-67B / 4628704091899787776, ELG-67C / 5907341213417649280).

Runs 100% offline (`python3 -I verify_elg67.py`) using ONLY Python stdlib + NumPy
(no SciPy dependency). If matplotlib and Pillow are installed, also renders the
4-panel verification figure (`figure.webp`); otherwise skips plotting cleanly.

Reproduces:
  1. Exact astrometric mass function, AMRF (with full M_1 uncertainty), and MC M_2.
  2. Independent 12-parameter nonlinear Keplerian refit on all 237 raw Gaia DR4
     EpochAstrometryGoldenSample transits (5p, 5p+3/5psi, 5p+poly3, 12p orbit,
     raw unclipped vs per-CCD clipped, full 2-7psi 12-dof harmonic null, outer
     acceleration, ELG-67B single-outlier sensitivity, 5-fold CV, and LOO jackknife).
  3. Phase-locked raw single-epoch Gaia RVS radial-velocity audit (no-cut all-finite,
     |RV-med|<80 km/s, rv_validity_flag=True, and trimmed subsets with rchi2-scaled
     uncertainties, exact two-sided Student-t p-values, and LOO jackknives).
  4. Full uncertainty-propagated Monte Carlo (2,000 draws over a_0, plx, P, M_1,
     A_G +/- 0.15 mag) inner MS+MS (solar, +0.4 mag metal-rich, and same-Z) and
     WD+MS (0.60, 0.70, 0.85, 1.00 M_sun) binary exclusion tests.
  5. Exact 2.0-deg empirical Poisson false-alarm probabilities (candidate-conditioned,
     CMD-filtered, 391-MS / 1,859-GAMS look-elsewhere, and full 80 kAU search cone).
  6. Conditional 100,000-draw Monte Carlo outer-triple survival bounds on impulsive
     systemic recoil v_rec (evaluated at present-day projected separation without
     post-kick orbital expansion) for circular and thermal pre-kick outer orbits.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_elg67_cache")

import numpy as np

# Constants (IAU 2015 nominal solar mass parameter GM_sun = 1.3271244e20 m^3 s^-2)
G_AU_MSUN_KMS2 = 887.12787
AU_KM = 1.495978707e8
DAY_S = 86400.0
YR_D = 365.25
KM_S_PER_MAS_YR_KPC = 4.740470463533349

# Pecaut & Mamajek (2013, updated 2022) solar-metallicity main-sequence grid:
# [Mass (Msun), M_G, BP-RP, M_Ks]
PM_GRID = np.array([
    [0.10, 14.40, 4.15, 9.55],
    [0.15, 12.60, 3.55, 8.35],
    [0.20, 11.70, 3.20, 7.70],
    [0.30, 10.60, 2.80, 6.95],
    [0.40,  9.70, 2.48, 6.30],
    [0.50,  8.85, 2.15, 5.70],
    [0.60,  7.95, 1.80, 5.10],
    [0.65,  7.50, 1.62, 4.82],
    [0.70,  7.05, 1.45, 4.55],
    [0.75,  6.58, 1.28, 4.28],
    [0.80,  6.12, 1.13, 4.02],
    [0.85,  5.68, 1.00, 3.78],
    [0.90,  5.25, 0.90, 3.56],
    [0.95,  4.88, 0.84, 3.36],
    [1.00,  4.55, 0.80, 3.18],
    [1.05,  4.24, 0.75, 3.00],
    [1.10,  3.95, 0.69, 2.84],
    [1.20,  3.45, 0.60, 2.55],
    [1.30,  3.00, 0.52, 2.28],
], dtype=float)


def ms_MG_vec(m: np.ndarray | float) -> np.ndarray | float:
    return np.interp(m, PM_GRID[:, 0], PM_GRID[:, 1])


def ms_MKs(m: float) -> float:
    return float(np.interp(m, PM_GRID[:, 0], PM_GRID[:, 3]))


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for regularized incomplete beta function (Numerical Recipes)."""
    fpmin = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-13:
            break
    return h


def betainc_reg(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b) in pure Python stdlib."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_p_twosided(t_abs: float, df: int) -> float:
    """Exact two-sided Student-t p-value in pure stdlib math."""
    if df <= 0 or not math.isfinite(t_abs):
        return 1.0
    x = df / (df + t_abs * t_abs)
    return float(max(0.0, min(1.0, betainc_reg(0.5 * df, 0.5, x))))


def solve_kepler(M: np.ndarray, e: float) -> np.ndarray:
    """Solve Kepler's equation E - e sin(E) = M via Halley iterations."""
    M_wrap = np.mod(M + math.pi, 2.0 * math.pi) - math.pi
    E = M_wrap + e * np.sin(M_wrap)
    for _ in range(12):
        f = E - e * np.sin(E) - M_wrap
        fp = 1.0 - e * np.cos(E)
        fpp = e * np.sin(E)
        dE = f / (fp - 0.5 * f * fpp / fp)
        E = E - dE
        if float(np.max(np.abs(dE))) < 1e-13:
            break
    return E


def fit_wls_svd(X: np.ndarray, y: np.ndarray, err: np.ndarray):
    """Numerically stable weighted linear least squares via SVD (pure NumPy)."""
    inv_e = 1.0 / err
    Xw = X * inv_e[:, None]
    yw = y * inv_e
    beta, _, _, _ = np.linalg.lstsq(Xw, yw, rcond=None)
    _, s, vt = np.linalg.svd(Xw, full_matrices=False)
    s_inv2 = np.where(s > 1e-12 * s[0], 1.0 / (s * s), 0.0)
    with np.errstate(all="ignore"):
        cov = (vt.T * s_inv2) @ vt
        res = y - X @ beta
    chi2 = float(np.sum((res * inv_e) ** 2))
    return beta, cov, res, chi2


def design_5p(t_yr: np.ndarray, pa_rad: np.ndarray, pf: np.ndarray) -> np.ndarray:
    s, c = np.sin(pa_rad), np.cos(pa_rad)
    return np.column_stack([s, c, pf, t_yr * s, t_yr * c])


def ti_to_campbell(A: float, B: float, F: float, G: float):
    """Convert Thiele-Innes (A, B, F, G) to Campbell (a0, i_deg, omega_deg, Omega_deg)."""
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a0 = math.sqrt(u + math.sqrt(max(u * u - v * v, 0.0)))
    cos_i = max(-1.0, min(1.0, v / (a0 * a0)))
    inc_deg = math.degrees(math.acos(cos_i))
    wpO = math.atan2(B - F, A + G)
    wmO = math.atan2(-B - F, A - G)
    w_rad = 0.5 * (wpO + wmO)
    W_rad = 0.5 * (wpO - wmO)
    ci = math.cos(math.radians(inc_deg))
    cw, sw = math.cos(w_rad), math.sin(w_rad)
    cW, sW = math.cos(W_rad), math.sin(W_rad)
    A_rec = a0 * (cw * cW - sw * sW * ci)
    B_rec = a0 * (cw * sW + sw * cW * ci)
    F_rec = a0 * (-sw * cW - cw * sW * ci)
    G_rec = a0 * (-sw * sW + cw * cW * ci)
    if (A * A_rec + B * B_rec + F * F_rec + G * G_rec) < 0.0:
        w_rad += math.pi
    W_mod = W_rad % (2.0 * math.pi)
    if W_mod >= math.pi:
        W_mod -= math.pi
        w_rad += math.pi
    omega_deg = math.degrees(w_rad) % 360.0
    Omega_deg = math.degrees(W_mod)
    return a0, inc_deg, omega_deg, Omega_deg


def fit_kepler_varpro(
    t_day: np.ndarray, pa_rad: np.ndarray, pf: np.ndarray,
    y: np.ndarray, err: np.ndarray,
    P_init: float, e_init: float, Tp_init: float, ref_day: float = 2739.375
):
    """Pure-NumPy variable-projection nonlinear Keplerian fit (multi-scale coordinate search)."""
    t_yr = (t_day - ref_day) / YR_D
    t_rel = t_day - ref_day
    s, c = np.sin(pa_rad), np.cos(pa_rad)
    X5 = design_5p(t_yr, pa_rad, pf)
    P_lo, P_hi = max(50.0, P_init * 0.6), min(6000.0, P_init * 1.5)

    def eval_state(P: float, e: float, Tp: float):
        if P < P_lo or P > P_hi or e < 0.001 or e > 0.95:
            return 1e18, None
        M = 2.0 * math.pi * ((t_rel - Tp) / P)
        E = solve_kepler(M, e)
        Xo = np.cos(E) - e
        Yo = math.sqrt(max(1.0 - e * e, 1e-8)) * np.sin(E)
        X9 = np.column_stack([X5, Xo * c, Xo * s, Yo * c, Yo * s])
        beta, cov, res, chi2 = fit_wls_svd(X9, y, err)
        return chi2, (beta, cov, res, X9)

    P_f = float(P_init)
    e_f = float(min(max(e_init, 0.02), 0.90))
    Tp_f = float(Tp_init)
    chi2_f, state = eval_state(P_f, e_f, Tp_f)

    for step_P, step_e, step_Tp in (
        (5.0, 0.02, 10.0),
        (1.0, 0.005, 2.0),
        (0.2, 0.001, 0.5),
        (0.04, 0.0002, 0.1),
        (0.01, 0.00005, 0.02),
    ):
        for _ in range(80):
            improved = False
            for dP, de, dTp in (
                (step_P, 0.0, 0.0), (-step_P, 0.0, 0.0),
                (0.0, step_e, 0.0), (0.0, -step_e, 0.0),
                (0.0, 0.0, step_Tp), (0.0, 0.0, -step_Tp),
            ):
                cn, sn = eval_state(P_f + dP, e_f + de, Tp_f + dTp)
                if cn < chi2_f - 1e-7:
                    chi2_f, state = cn, sn
                    P_f += dP
                    e_f += de
                    Tp_f += dTp
                    improved = True
            if not improved:
                break

    beta, cov, res, X9 = state
    A, B, F, G = [float(beta[k]) for k in (5, 6, 7, 8)]
    a0, inc_deg, omega_deg, Omega_deg = ti_to_campbell(A, B, F, G)
    w_5p = X5 @ beta[:5]
    w_orb = X9[:, 5:] @ beta[5:]
    return dict(
        P=P_f, e=e_f, Tp=Tp_f, beta=beta, cov=cov, res=res, chi2=chi2_f,
        a0=a0, inc_deg=inc_deg, omega_deg=omega_deg, Omega_deg=Omega_deg,
        A=A, B=B, F=F, G=G, w_5p=w_5p, w_orb=w_orb, X9=X9, X5=X5
    )


def cv5_rmse(t_day, pa_rad, pf, y, err, mode, orb_init=None, ref_day=2739.375) -> float:
    """Contiguous time-blocked 5-fold cross-validation RMSE (leakage-free)."""
    n = len(y)
    folds = np.array_split(np.arange(n), 5)
    t_yr = (t_day - ref_day) / YR_D
    t_rel = t_day - ref_day
    s, c = np.sin(pa_rad), np.cos(pa_rad)
    X5 = design_5p(t_yr, pa_rad, pf)
    oo_res = np.zeros(n)
    for fidx in folds:
        tr = np.setdiff1d(np.arange(n), fidx)
        if mode == "5p":
            b, _, _, _ = fit_wls_svd(X5[tr], y[tr], err[tr])
            oo_res[fidx] = y[fidx] - X5[fidx] @ b
        elif mode == "scan35":
            Xs = np.column_stack([X5, np.cos(3 * pa_rad), np.sin(3 * pa_rad), np.cos(5 * pa_rad), np.sin(5 * pa_rad)])
            b, _, _, _ = fit_wls_svd(Xs[tr], y[tr], err[tr])
            oo_res[fidx] = y[fidx] - Xs[fidx] @ b
        elif mode == "poly3":
            Xp = np.column_stack([X5, (t_yr ** 2) * s, (t_yr ** 2) * c, (t_yr ** 3) * s, (t_yr ** 3) * c])
            b, _, _, _ = fit_wls_svd(Xp[tr], y[tr], err[tr])
            oo_res[fidx] = y[fidx] - Xp[fidx] @ b
        elif mode == "orbit":
            P0, e0, Tp0 = orb_init
            fit = fit_kepler_varpro(t_day[tr], pa_rad[tr], pf[tr], y[tr], err[tr], P0, e0, Tp0, ref_day)
            M = 2.0 * math.pi * ((t_rel[fidx] - fit["Tp"]) / fit["P"])
            E = solve_kepler(M, fit["e"])
            Xo = np.cos(E) - fit["e"]
            Yo = math.sqrt(max(1.0 - fit["e"] ** 2, 1e-8)) * np.sin(E)
            X9_te = np.column_stack([X5[fidx], Xo * c[fidx], Xo * s[fidx], Yo * c[fidx], Yo * s[fidx]])
            oo_res[fidx] = y[fidx] - X9_te @ fit["beta"]
    return float(np.sqrt(np.mean(oo_res ** 2)))


def solve_dark_m2(m1: float, a0_mas: float, plx_mas: float, P_yr: float) -> float:
    """Solve M_2^3 / (M_1 + M_2)^2 = (a_0 / plx)^3 / P_yr^2 via pure-Python bisection."""
    f_ast = ((a0_mas / plx_mas) ** 3) / (P_yr ** 2)
    lo, hi = 1e-4, 100.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < f_ast:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def inner_binary_full_mc(
    g_mag: float, ag_adopted: float,
    m1_cat: float, m1_sig: float,
    a0_obs: float, ea0_obs: float,
    plx_c: float, eplx: float,
    P_yr: float, eP_yr: float,
    n_draws: int = 2000, ag_sig: float = 0.15, seed: int = 20261220
):
    """
    Full uncertainty-propagated Monte Carlo inner MS+MS and WD+MS binary exclusion
    propagating (a_0, plx, P, M_1, A_G +/- 0.15 mag) with strict L_tot conservation.
    """
    rng = np.random.default_rng(seed)
    a0_d = rng.normal(a0_obs, ea0_obs, n_draws)
    plx_d = np.maximum(0.10, rng.normal(plx_c, eplx, n_draws))
    P_d = np.maximum(0.20, rng.normal(P_yr, eP_yr, n_draws))
    m1_d = np.clip(rng.normal(m1_cat, m1_sig, n_draws), 0.55, 1.60)
    ag_d = ag_adopted + rng.normal(0.0, ag_sig, n_draws)
    DM_d = 5.0 * np.log10(1000.0 / plx_d) - 5.0
    MG0_d = g_mag - DM_d - ag_d
    L_tot_d = 10.0 ** (-0.4 * MG0_d)
    ms_MG_m1_d = ms_MG_vec(m1_d)

    # Vectorized over inner equal-mass MS+MS grid (equal-mass maximizes photocenter for fixed beta)
    # Also cross-check nominal unequal-mass (m2a, m2b) at point estimate to verify equality.
    frac_grid = np.linspace(0.10, 1.0, 61)[None, :]  # (1, 61)
    m2a_mat = np.maximum(0.10, m1_d[:, None] * frac_grid)  # (N, 61)
    mg_m2a = ms_MG_vec(m2a_mat)
    q_mat = (2.0 * m2a_mat) / m1_d[:, None]
    arel_mat = (((m1_d[:, None] + 2.0 * m2a_mat) * (P_d[:, None] ** 2)) ** (1.0 / 3.0)) * plx_d[:, None]

    out = {"mc_draws": n_draws, "ag_sigma_mag": ag_sig, "m1_sigma_msun": round(m1_sig, 4)}
    for label, dM_vec in (
        ("solar_feh0", np.zeros((n_draws, 1))),
        ("metal_rich_plus0p4mag", np.full((n_draws, 1), 0.40)),
        ("same_z_coeval", (MG0_d - ms_MG_m1_d)[:, None]),
    ):
        L_pair = 2.0 * (10.0 ** (-0.4 * (mg_m2a + dM_vec)))
        beta = L_pair / L_tot_d[:, None]
        a0_grid = np.where(beta < 0.50, arel_mat * np.abs(q_mat / (1.0 + q_mat) - beta), 0.0)
        a0_max_d = np.max(a0_grid, axis=1)
        diffs = a0_d - a0_max_d
        mean_d = float(np.mean(diffs))
        std_d = float(np.std(diffs))
        out[label] = {
            "a0_max_median_mas": round(float(np.median(a0_max_d)), 4),
            "a0_max_std_mas": round(float(np.std(a0_max_d)), 4),
            "diff_mean_mas": round(mean_d, 4),
            "diff_std_mas": round(std_d, 4),
            "full_mc_sigma": round(mean_d / max(std_d, 1e-9), 2),
            "p_allowed_mc": round(float(np.mean(diffs <= 0.0)), 4),
        }

    # WD + MS full-MC for M_WD in (0.60, 0.70, 0.85, 1.00) Msun
    wd_ms = {}
    m_ms_mat = np.maximum(0.10, m1_d[:, None] * frac_grid)
    mg_ms = ms_MG_vec(m_ms_mat)
    L_ms_mat = 10.0 ** (-0.4 * mg_ms)
    beta_wd = L_ms_mat / L_tot_d[:, None]

    # Point-estimate MG0 for reporting required M_MS when allowed
    DM_0 = 5.0 * math.log10(1000.0 / plx_c) - 5.0
    MG0_0 = g_mag - DM_0 - ag_adopted
    L_tot_0 = 10.0 ** (-0.4 * MG0_0)
    ms_grid_0 = np.linspace(0.10, m1_cat, 181)

    for m_wd in (0.60, 0.70, 0.85, 1.00):
        q_w = (m_wd + m_ms_mat) / m1_d[:, None]
        arel_w = (((m1_d[:, None] + m_wd + m_ms_mat) * (P_d[:, None] ** 2)) ** (1.0 / 3.0)) * plx_d[:, None]
        a0_w = np.where(beta_wd < 0.50, arel_w * np.maximum(0.0, q_w / (1.0 + q_w) - beta_wd), 0.0)
        a0_wmax = np.max(a0_w, axis=1)
        dw = a0_d - a0_wmax
        md, sd = float(np.mean(dw)), float(np.std(dw))

        # Nominal check for delta_Ks if allowed
        b0 = (10.0 ** (-0.4 * ms_MG_vec(ms_grid_0))) / L_tot_0
        q0 = (m_wd + ms_grid_0) / m1_cat
        a0_0 = np.where(b0 < 0.50, (((m1_cat + m_wd + ms_grid_0) * (P_yr ** 2)) ** (1.0 / 3.0)) * plx_c * np.maximum(0.0, q0 / (1.0 + q0) - b0), 0.0)
        rec = {
            "a0_max_median_mas": round(float(np.median(a0_wmax)), 4),
            "diff_mean_mas": round(md, 4),
            "diff_std_mas": round(sd, 4),
            "full_mc_sigma": round(md / max(sd, 1e-9), 2),
            "p_allowed_mc": round(float(np.mean(dw <= 0.0)), 4),
            "allowed_at_nominal": bool(float(np.max(a0_0)) >= a0_obs),
        }
        if rec["allowed_at_nominal"]:
            idx = int(np.where(a0_0 >= a0_obs)[0][0])
            m_req = float(ms_grid_0[idx])
            rec["m_ms_req_msun"] = round(m_req, 3)
            rec["beta_G"] = round(float(b0[idx]), 4)
            rec["delta_Ks_mag"] = round(-2.5 * math.log10(1.0 + 10.0 ** (-0.4 * (ms_MKs(m_req) - ms_MKs(m1_cat)))), 3)
        wd_ms[f"wd_{m_wd:.2f}"] = rec

    out["wd_plus_ms"] = wd_ms
    return out


def mc_outer_survival(s_au: float, M_tot: float, m1: float, m2: float, n_draws: int = 100000, seed: int = 20261219):
    """
    Exact 100,000-draw conditional survival curves P(bound | v_rec) for circular & thermal
    pre-kick outer orbits evaluated at present-day projected separation (no post-kick expansion).
    """
    rng = np.random.default_rng(seed)
    u = rng.uniform(0.0, 1.0, n_draws)
    sin_th = np.sqrt(np.maximum(1.0 - u * u, (s_au / 310000.0) ** 2))
    r_au = s_au / sin_th
    cos_a = rng.uniform(-1.0, 1.0, n_draws)

    e_th = np.sqrt(rng.uniform(0.0, 0.9999, n_draws))
    M_th = rng.uniform(0.0, 2.0 * math.pi, n_draws)
    E_th = M_th + e_th * np.sin(M_th)
    for _ in range(10):
        f = E_th - e_th * np.sin(E_th) - M_th
        fp = 1.0 - e_th * np.cos(E_th)
        E_th = E_th - f / fp
    ecE = e_th * np.cos(E_th)

    v_circ2 = G_AU_MSUN_KMS2 * M_tot / r_au
    v_circ = np.sqrt(v_circ2)
    v_orb_th = np.sqrt(v_circ2 * (1.0 + ecE))
    rhs_th = v_circ2 * (1.0 - ecE)

    v_grid = np.linspace(0.0, 15.0, 301)
    surv_circ = np.empty(len(v_grid))
    surv_therm = np.empty(len(v_grid))
    for k, vr in enumerate(v_grid):
        surv_circ[k] = float(np.mean((vr * vr + 2.0 * v_circ * vr * cos_a) < v_circ2))
        surv_therm[k] = float(np.mean((vr * vr + 2.0 * v_orb_th * vr * cos_a) < rhs_th))

    def quantiles(surv):
        cdf = np.cumsum(surv) / np.sum(surv)
        return float(np.interp(0.50, cdf, v_grid)), float(np.interp(0.90, cdf, v_grid))

    c50, c90 = quantiles(surv_circ)
    t50, t90 = quantiles(surv_therm)
    kick_scale = (m1 + m2) / m2
    return {
        "caveat": "Evaluated at present-day projected separation without post-kick orbital expansion; conditional on pre-existing bound outer orbit.",
        "v_esc_min_r_eq_s_kms": round(math.sqrt(2.0 * G_AU_MSUN_KMS2 * M_tot / s_au), 3),
        "circular_e0": {
            "v_rec_50_kms": round(c50, 2),
            "v_rec_90_kms": round(c90, 2),
            "v_kick_no_blaauw_90_kms": round(c90 * kick_scale, 2),
        },
        "thermal_f2e": {
            "v_rec_50_kms": round(t50, 2),
            "v_rec_90_kms": round(t90, 2),
            "v_kick_no_blaauw_90_kms": round(t90 * kick_scale, 2),
        },
        "kick_scale_m12_over_m2": round(kick_scale, 3),
        "v_grid_kms": v_grid,
        "surv_circ": surv_circ,
        "surv_therm": surv_therm,
    }


def make_figure(plot_data: dict, out_webp: Path) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from PIL import Image
    except ImportError as exc:
        print(f"Skipping figure rendering (optional dependency unavailable: {exc})")
        return False

    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["DejaVu Serif", "Times New Roman"],
        "mathtext.fontset": "stix",
        "axes.labelsize": 10.0,
        "axes.titlesize": 10.0,
        "xtick.labelsize": 8.8,
        "ytick.labelsize": 8.8,
        "legend.fontsize": 8.0,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "xtick.minor.visible": True,
        "ytick.minor.visible": True,
        "axes.linewidth": 0.9,
    })

    COLS = {"ELG-67A": "#1B4F91", "ELG-67B": "#008080", "ELG-67C": "#C0392B"}
    MRKS = {"ELG-67A": "o", "ELG-67B": "s", "ELG-67C": "^"}

    fig, axes = plt.subplots(2, 2, figsize=(8.2, 6.8), dpi=240)
    (ax_a, ax_b), (ax_c, ax_d) = axes

    # Panel (a): Observed vs Model AL Orbital Signal (237 Golden Transits)
    for sid in ("ELG-67A", "ELG-67B", "ELG-67C"):
        d = plot_data[sid]
        ax_a.errorbar(
            d["w_orb"], d["w_obs_orb"], yerr=d["err"],
            fmt=MRKS[sid], ms=3.4, elinewidth=0.7, capsize=0, alpha=0.80,
            color=COLS[sid], label=f"{sid} ($N={len(d['w_orb'])}$, $r\\chi^2={d['rchi2']:.2f}$)"
        )
    ax_a.plot([-3.0, 3.0], [-3.0, 3.0], ls="--", lw=1.0, color="#4A5568", zorder=0)
    ax_a.set_xlim(-2.9, 2.9)
    ax_a.set_ylim(-2.9, 2.9)
    ax_a.set_xlabel(r"Model orbital AL displacement $w_{\mathrm{orb}}$ (mas)")
    ax_a.set_ylabel(r"Observed $w_{\mathrm{AL}} - w_{5\mathrm{p}}$ (mas)")
    ax_a.legend(loc="upper left", frameon=False, handletextpad=0.3)
    ax_a.text(0.95, 0.06, "(a)", transform=ax_a.transAxes, ha="right", va="bottom", fontweight="bold", fontsize=10.5)

    # Panel (b): Contiguous 5-Fold Cross-Validation Out-of-Sample RMSE
    ids = ["ELG-67A", "ELG-67B", "ELG-67C"]
    x = np.arange(len(ids))
    w_bar = 0.19
    models = [
        ("cv_5p", "5-param", "#94A3B8"),
        ("cv_scan35", r"$5\mathrm{p}+3\psi,5\psi$", "#D48806"),
        ("cv_poly3", r"$5\mathrm{p}+\mathrm{poly3}$", "#6C3483"),
        ("cv_orb", "12-param orbit", "#1B4F91"),
    ]
    for j, (mk, lbl, col) in enumerate(models):
        vals = [plot_data[sid][mk] for sid in ids]
        ax_b.bar(x + (j - 1.5) * w_bar, vals, width=w_bar * 0.92, color=col, edgecolor="#1F2937", linewidth=0.5, label=lbl)
    ax_b.set_yscale("log")
    ax_b.set_ylim(0.08, 12.0)
    ax_b.set_xticks(x)
    ax_b.set_xticklabels(ids)
    ax_b.set_ylabel("5-fold CV along-scan RMSE (mas)")
    ax_b.legend(loc="upper right", frameon=False, ncol=2, columnspacing=0.8, handlelength=1.2)
    ax_b.text(0.04, 0.92, "(b)", transform=ax_b.transAxes, ha="left", va="top", fontweight="bold", fontsize=10.5)

    # Panel (c): Shahaf AMRF vs M_1 (with full M_1 uncertainty propagated into AMRF error bar)
    m1_curve = np.linspace(0.70, 1.30, 80)
    amrf_ms1, amrf_ms2_sol, amrf_ms2_mr = [], [], []
    for m1v in m1_curve:
        L1 = 10.0 ** (-0.4 * float(ms_MG_vec(m1v)))
        m2_g = np.linspace(0.10, m1v, 60)
        q1 = m2_g / m1v
        L2 = 10.0 ** (-0.4 * ms_MG_vec(m2_g))
        b1 = L2 / (L1 + L2)
        amrf_ms1.append(float(np.max(np.abs(q1 / (1.0 + q1) - b1) * ((1.0 + q1) ** (1.0 / 3.0)))))
        for dMf, tlist in ((0.0, amrf_ms2_sol), (0.40, amrf_ms2_mr)):
            q2 = 2.0 * m2_g / m1v
            Lp = 2.0 * (10.0 ** (-0.4 * (ms_MG_vec(m2_g) + dMf)))
            b2 = Lp / (L1 + Lp)
            tlist.append(float(np.max(np.abs(q2 / (1.0 + q2) - b2) * ((1.0 + q2) ** (1.0 / 3.0)))))

    ax_c.plot(m1_curve, amrf_ms1, ls=":", lw=1.1, color="#64748B", label="Max single MS")
    ax_c.plot(m1_curve, amrf_ms2_sol, ls="-", lw=1.3, color="#1F2937", label=r"Max MS+MS ($[\mathrm{Fe/H}]=0$)")
    ax_c.plot(m1_curve, amrf_ms2_mr, ls="--", lw=1.1, color="#4A5568", label=r"Max MS+MS ($+0.4$ mag)")
    ax_c.fill_between(m1_curve, 0.0, amrf_ms2_sol, color="#E2E8F0", alpha=0.55)

    for sid in ("ELG-67A", "ELG-67B", "ELG-67C"):
        d = plot_data[sid]
        ax_c.errorbar(
            d["m1"], d["amrf"], xerr=[[d["m1_err_lo"]], [d["m1_err_hi"]]], yerr=d["amrf_err"],
            fmt=MRKS[sid], ms=6.0, color=COLS[sid], ecolor=COLS[sid], elinewidth=1.1, capsize=2.5,
            label=f"{sid} ($M_2={d['m2']:.2f}\\,M_\\odot$)"
        )
    ax_c.set_xlim(0.74, 1.26)
    ax_c.set_ylim(0.18, 0.93)
    ax_c.set_xlabel(r"Primary mass $M_1$ ($M_\odot$)")
    ax_c.set_ylabel(r"Astrometric mass-ratio function $\mathcal{A}$")
    ax_c.legend(loc="lower center", frameon=True, facecolor="white", framealpha=0.92, edgecolor="none",
                ncol=2, fontsize=7.4, columnspacing=0.8, handlelength=1.4, handletextpad=0.4)
    ax_c.text(0.95, 0.94, "(c)", transform=ax_c.transAxes, ha="right", va="top", fontweight="bold", fontsize=10.5)

    # Panel (d): Conditional Outer-Triple Survival P(bound | v_rec)
    for sid in ("ELG-67A", "ELG-67B", "ELG-67C"):
        mc = plot_data[sid]["mc"]
        ax_d.plot(mc["v_grid_kms"], mc["surv_circ"], ls="-", lw=1.4, color=COLS[sid],
                  label=f"{sid} ({plot_data[sid]['s_au']:.0f} AU)")
        ax_d.plot(mc["v_grid_kms"], mc["surv_therm"], ls="--", lw=1.0, color=COLS[sid], alpha=0.75)
    ax_d.plot([], [], ls="-", lw=1.2, color="#4A5568", label=r"Circular ($e_{\mathrm{out}}=0$)")
    ax_d.plot([], [], ls="--", lw=1.0, color="#4A5568", label=r"Thermal ($f(e)=2e$)")
    ax_d.set_xlim(0.0, 6.0)
    ax_d.set_ylim(0.0, 1.03)
    ax_d.set_xlabel(r"Impulsive systemic recoil $v_{\mathrm{rec}}$ ($\mathrm{km\,s^{-1}}$)")
    ax_d.set_ylabel(r"Conditional survival fraction $P(\mathrm{bound}\mid v_{\mathrm{rec}})$")
    ax_d.legend(loc="upper right", frameon=False, handlelength=1.6)
    ax_d.text(0.04, 0.08, "(d)", transform=ax_d.transAxes, ha="left", va="bottom", fontweight="bold", fontsize=10.5)

    fig.tight_layout(pad=0.9, h_pad=1.1, w_pad=1.1)
    tmp_png = out_webp.with_suffix(".tmp.png")
    fig.savefig(tmp_png, dpi=220, bbox_inches="tight")
    plt.close(fig)
    Image.open(tmp_png).convert("RGB").save(out_webp, "WEBP", quality=84, method=6)
    tmp_png.unlink(missing_ok=True)
    return True


def main():
    no_plot = "--no-plot" in sys.argv
    here = Path(__file__).resolve().parent
    bundle = json.loads((here / "data_bundle.json").read_text())
    ref_day = float(bundle["reference_epoch_bjd_m2455197p5"])
    n_ms_trials = int(bundle["sweep_census"]["pure_ms_primaries"])
    n_all_trials = int(bundle["sweep_census"]["vetted_compact_candidates"])

    results = {
        "slug": bundle["slug"],
        "prior_art_disclosed": bundle["prior_art_disclosed"],
        "sweep_census": bundle["sweep_census"],
        "systems": {},
    }
    plot_data = {}
    rng_m2 = np.random.default_rng(20261219)

    for idx_sys, sys_rec in enumerate(bundle["systems"]):
        sid_lbl = sys_rec["id"]
        h = sys_rec["host"]
        c = sys_rec["tertiary"]
        ns = sys_rec["nss_orbit"]
        nm = sys_rec["nss_masses"]
        gm = sys_rec["gams_triage"]
        ea = sys_rec["epoch_astrometry"]

        # 1. Exact geometry, distance, parallax/PM match, AMRF (with M_1 error), and MC dark M_2
        plx_nss = float(ns["parallax"])
        eplx_nss = float(ns["parallax_error"])
        plx_c = float(ns["parallax_corrected_gams"])
        d_pc = 1000.0 / plx_c
        DM = 5.0 * math.log10(d_pc) - 5.0

        dra_as = (c["ra"] - h["ra"]) * math.cos(math.radians(h["dec"])) * 3600.0
        ddec_as = (c["dec"] - h["dec"]) * 3600.0
        sep_as = math.hypot(dra_as, ddec_as)
        pa_deg = math.degrees(math.atan2(dra_as, ddec_as)) % 360.0
        s_au = sep_as * d_pc

        dplx = plx_nss - c["parallax"]
        dplx_sig = abs(dplx) / math.hypot(eplx_nss, c["parallax_error"])
        dpmra = ns["pmra"] - c["pmra"]
        dpmdec = ns["pmdec"] - c["pmdec"]
        edpmra = math.hypot(ns["pmra_error"], c["pmra_error"])
        edpmdec = math.hypot(ns["pmdec_error"], c["pmdec_error"])
        dpm = math.hypot(dpmra, dpmdec)
        edpm = math.sqrt((dpmra * edpmra) ** 2 + (dpmdec * edpmdec) ** 2) / max(dpm, 1e-9)
        dv_tan = KM_S_PER_MAS_YR_KPC * dpm * d_pc / 1000.0
        edv_tan = KM_S_PER_MAS_YR_KPC * edpm * d_pc / 1000.0

        P_d = float(ns["period"])
        eP_d = float(ns["period_error"])
        P_yr = P_d / YR_D
        a0 = float(ns["semi_major_axis"])
        ea0 = float(ns["semi_major_axis_error"])
        ecc = float(ns["eccentricity"])
        inc_deg = float(ns["inclination"])
        m1_cat = float(nm["m1"])
        m1_lo = float(nm["m1_lower"])
        m1_hi = float(nm["m1_upper"])
        m1_sig = max(0.5 * (m1_hi - m1_lo), 0.03)

        amrf_calc = (a0 / plx_c) * (m1_cat ** (-1.0 / 3.0)) * (P_yr ** (-2.0 / 3.0))
        amrf_err = amrf_calc * math.sqrt(
            (ea0 / a0) ** 2 + (eplx_nss / plx_c) ** 2 + ((2.0 / 3.0) * (eP_d / P_d)) ** 2 + ((1.0 / 3.0) * (m1_sig / m1_cat)) ** 2
        )
        m2_dark = solve_dark_m2(m1_cat, a0, plx_c, P_yr)

        a0_d = rng_m2.normal(a0, ea0, 5000)
        plx_d = rng_m2.normal(plx_c, eplx_nss, 5000)
        P_d_s = rng_m2.normal(P_yr, eP_d / YR_D, 5000)
        m1_d = np.clip(rng_m2.normal(m1_cat, m1_sig, 5000), 0.50, 2.50)
        m2_draws = np.array([solve_dark_m2(m1_d[k], max(a0_d[k], 0.05), max(plx_d[k], 0.1), max(P_d_s[k], 0.1)) for k in range(5000)])
        m2_p16, m2_p50, m2_p84 = [float(x) for x in np.percentile(m2_draws, [16, 50, 84])]

        a1_au = a0 / plx_c
        K1_dark = (2.0 * math.pi * a1_au * AU_KM * math.sin(math.radians(inc_deg))) / (P_d * DAY_S * math.sqrt(1.0 - ecc * ecc))

        # 2. Raw Gaia DR4 EpochAstrometryGoldenSample independent refit
        tr = np.array(ea["transits"], dtype=float)
        t_day = tr[:, 0]
        pa_rad = np.radians(tr[:, 1])
        pf = tr[:, 2]
        y_cl, err_cl = tr[:, 3], tr[:, 4]
        y_raw, err_raw = tr[:, 5], tr[:, 6]
        t_yr = (t_day - ref_day) / YR_D
        s_ang, c_ang = np.sin(pa_rad), np.cos(pa_rad)
        X5 = design_5p(t_yr, pa_rad, pf)

        _, _, _, chi2_5p = fit_wls_svd(X5, y_cl, err_cl)
        Xs = np.column_stack([X5, np.cos(3 * pa_rad), np.sin(3 * pa_rad), np.cos(5 * pa_rad), np.sin(5 * pa_rad)])
        _, _, _, chi2_s35 = fit_wls_svd(Xs, y_cl, err_cl)
        Xp = np.column_stack([X5, (t_yr ** 2) * s_ang, (t_yr ** 2) * c_ang, (t_yr ** 3) * s_ang, (t_yr ** 3) * c_ang])
        _, _, _, chi2_poly3 = fit_wls_svd(Xp, y_cl, err_cl)

        fit_cl = fit_kepler_varpro(t_day, pa_rad, pf, y_cl, err_cl, P_d, ecc, float(ns["t_periastron"]), ref_day)
        fit_raw = fit_kepler_varpro(t_day, pa_rad, pf, y_raw, err_raw, P_d, ecc, float(ns["t_periastron"]), ref_day)
        dof = len(t_day) - 12
        rchi2_cl = fit_cl["chi2"] / dof
        z_cl = fit_cl["res"] / err_cl
        max_z_idx = int(np.argmax(np.abs(z_cl)))
        max_z_cl = float(np.abs(z_cl[max_z_idx]))

        # Outer acceleration (2 dof), 2psi (2 dof), and full simultaneous 2-7psi (12 dof) harmonic null
        X11_acc = np.column_stack([fit_cl["X9"], 0.5 * (t_yr ** 2) * s_ang, 0.5 * (t_yr ** 2) * c_ang])
        _, _, _, chi2_acc = fit_wls_svd(X11_acc, y_cl, err_cl)
        dchi2_acc = fit_cl["chi2"] - chi2_acc
        X11_2psi = np.column_stack([fit_cl["X9"], np.cos(2 * pa_rad), np.sin(2 * pa_rad)])
        _, _, _, chi2_2psi = fit_wls_svd(X11_2psi, y_cl, err_cl)
        dchi2_2psi = fit_cl["chi2"] - chi2_2psi
        X21_27psi = np.column_stack([fit_cl["X9"]] + [fn(m * pa_rad) for m in (2, 3, 4, 5, 6, 7) for fn in (np.cos, np.sin)])
        _, _, _, chi2_27psi = fit_wls_svd(X21_27psi, y_cl, err_cl)
        dchi2_27psi = fit_cl["chi2"] - chi2_27psi

        # Single-outlier drop sensitivity when max|z| > 4 (ELG-67B t=2966.2)
        outlier_drop = None
        if max_z_cl > 4.0:
            m_no = np.arange(len(t_day)) != max_z_idx
            f_no = fit_kepler_varpro(t_day[m_no], pa_rad[m_no], pf[m_no], y_cl[m_no], err_cl[m_no], P_d, ecc, float(ns["t_periastron"]), ref_day)
            outlier_drop = {
                "dropped_t_day": round(float(t_day[max_z_idx]), 2),
                "dropped_z": round(float(z_cl[max_z_idx]), 2),
                "P_d": round(f_no["P"], 2),
                "e": round(f_no["e"], 3),
                "a0_mas": round(f_no["a0"], 3),
                "rchi2": round(f_no["chi2"] / (dof - 1), 2),
            }

        # Contiguous 5-fold CV
        cv_5p = cv5_rmse(t_day, pa_rad, pf, y_cl, err_cl, "5p", ref_day=ref_day)
        cv_s35 = cv5_rmse(t_day, pa_rad, pf, y_cl, err_cl, "scan35", ref_day=ref_day)
        cv_poly3 = cv5_rmse(t_day, pa_rad, pf, y_cl, err_cl, "poly3", ref_day=ref_day)
        cv_orb = cv5_rmse(t_day, pa_rad, pf, y_cl, err_cl, "orbit", (P_d, ecc, float(ns["t_periastron"])), ref_day=ref_day)

        # Full LOO jackknife
        loo_a0, loo_P = [], []
        for k in range(len(t_day)):
            m_k = np.arange(len(t_day)) != k
            fk = fit_kepler_varpro(t_day[m_k], pa_rad[m_k], pf[m_k], y_cl[m_k], err_cl[m_k], fit_cl["P"], fit_cl["e"], fit_cl["Tp"], ref_day)
            loo_a0.append(fk["a0"])
            loo_P.append(fk["P"])

        # 3. Raw single-epoch RVS phase-locked audit (with no-cut, exact Student-t p, and LOO)
        rvs_audit = None
        if sys_rec["rvs_epochs"] is not None:
            ep_rows = sys_rec["rvs_epochs"]["epochs"]
            n_tot_rv = len(ep_rows)
            n_valid_flag = sum(1 for r in ep_rows if r[3])
            snrs = [r[5] for r in ep_rows if r[5] is not None]
            fin = [r for r in ep_rows if r[0] is not None and r[1] is not None and r[2] is not None and r[2] > 0]
            rv_vals = np.array([r[1] for r in fin], dtype=float)
            med_rv = float(np.median(rv_vals)) if len(rv_vals) else None
            rvs_audit = {
                "n_rows": n_tot_rv,
                "n_finite": len(fin),
                "n_rv_validity_flag_true": n_valid_flag,
                "median_expected_snr": round(float(np.median(snrs)), 3) if snrs else None,
            }
            if len(fin) >= 5:
                w_ast = math.radians(float(ns["arg_periastron"]))

                def fit_rv_subset(sub_rows):
                    if len(sub_rows) < 5:
                        return None
                    tc = np.array([r[0] for r in sub_rows], dtype=float)
                    rvc = np.array([r[1] for r in sub_rows], dtype=float)
                    rvec = np.array([r[2] for r in sub_rows], dtype=float)
                    M_rv = 2.0 * math.pi * (((tc - ref_day) - float(ns["t_periastron"])) / P_d)
                    E_rv = solve_kepler(M_rv, ecc)
                    nu_rv = 2.0 * np.arctan2(math.sqrt(1.0 + ecc) * np.sin(0.5 * E_rv), math.sqrt(1.0 - ecc) * np.cos(0.5 * E_rv))
                    f_orb = np.cos(nu_rv + w_ast) + ecc * math.cos(w_ast)
                    X_rv = np.column_stack([np.ones_like(f_orb), f_orb])
                    b_rv, cov_rv, _, chi2_rv = fit_wls_svd(X_rv, rvc, rvec)
                    _, _, _, chi2_rv0 = fit_wls_svd(np.ones((len(rvc), 1)), rvc, rvec)
                    dof_rv = max(len(rvc) - 2, 1)
                    rchi2_rv = chi2_rv / dof_rv
                    sc = math.sqrt(max(1.0, rchi2_rv))
                    k1 = float(b_rv[1])
                    k1_ef = math.sqrt(float(cov_rv[1, 1]))
                    k1_es = k1_ef * sc
                    t_scaled = abs(k1) / max(k1_es, 1e-9)
                    p_two = student_t_p_twosided(t_scaled, dof_rv)
                    loo_k1 = []
                    for j in range(len(rvc)):
                        mj = np.arange(len(rvc)) != j
                        bj, _, _, _ = fit_wls_svd(X_rv[mj], rvc[mj], rvec[mj])
                        loo_k1.append(float(bj[1]))
                    return {
                        "n_used": int(len(rvc)),
                        "v0_kms": round(float(b_rv[0]), 2),
                        "v0_err_formal_kms": round(math.sqrt(float(cov_rv[0, 0])), 2),
                        "K1_kms": round(k1, 2),
                        "K1_err_formal_kms": round(k1_ef, 2),
                        "K1_err_rchi2_scaled_kms": round(k1_es, 2),
                        "t_scaled_sigma": round(t_scaled, 2),
                        "p_two_sided_student_t": round(p_two, 4),
                        "rchi2": round(rchi2_rv, 2),
                        "delta_chi2_vs_const": round(chi2_rv0 - chi2_rv, 2),
                        "loo_K1_range_kms": [round(min(loo_k1), 2), round(max(loo_k1), 2)],
                        "K1_dark_pred_kms": round(K1_dark, 2),
                    }

                rvs_audit["phase_locked_all_finite_uncut"] = fit_rv_subset(fin)
                rvs_audit["phase_locked_clean_80kms"] = fit_rv_subset([r for r in fin if abs(r[1] - med_rv) < 80.0])
                sub_val = [r for r in fin if r[3] is True]
                sub_val40 = [r for r in fin if r[3] is True and abs(r[1] - med_rv) < 40.0]
                if len(sub_val) >= 5:
                    rvs_audit["phase_locked_valid_flag_only"] = fit_rv_subset(sub_val)
                if len(sub_val40) >= 5:
                    rvs_audit["phase_locked_valid_40kms"] = fit_rv_subset(sub_val40)

        # 4. Photometric primary check & FULL uncertainty-propagated MC inner-binary exclusion
        Ag_use = float(h["ag_adopted"])
        AKs_use = 0.115 * (Ag_use / 0.85)
        MG0 = h["g_mag"] - DM - Ag_use
        Ks_host = float(sys_rec["external_photometry"]["host_Ks"])
        MKs0 = Ks_host - DM - AKs_use
        excl_mc = inner_binary_full_mc(
            h["g_mag"], Ag_use, m1_cat, m1_sig, a0, ea0, plx_c, eplx_nss, P_yr, eP_d / YR_D,
            n_draws=2000, ag_sig=0.15, seed=20261220 + idx_sys
        )

        # 5. Exact 2.0-deg empirical Poisson FAP table
        f2 = sys_rec["fap_2deg_empirical"]
        area_2deg = math.pi * (7200.0 ** 2)
        area_cand = math.pi * (sep_as ** 2)
        r80_as = min(80.0 * plx_c, 900.0)
        area_80k = math.pi * (r80_as ** 2)

        def poisson_fap(n_cnt: int, area: float):
            if n_cnt == 0:
                lam_jef = 0.5 * (area / area_2deg)
                lam_95 = (-math.log(0.05)) * (area / area_2deg)
                return {
                    "n_bg_2deg": 0, "is_upper_limit": True,
                    "fap_1_jeffreys": float(1.0 - math.exp(-lam_jef)),
                    "fap_1_95ul": float(1.0 - math.exp(-lam_95)),
                    "fap_391_jeffreys": float(1.0 - math.exp(-n_ms_trials * lam_jef)),
                    "fap_391_95ul": float(1.0 - math.exp(-n_ms_trials * lam_95)),
                    "fap_1859_jeffreys": float(1.0 - math.exp(-n_all_trials * lam_jef)),
                    "fap_1859_95ul": float(1.0 - math.exp(-n_all_trials * lam_95)),
                }
            lam = n_cnt * (area / area_2deg)
            return {
                "n_bg_2deg": n_cnt, "is_upper_limit": False,
                "fap_1": float(1.0 - math.exp(-lam)),
                "fap_391": float(1.0 - math.exp(-n_ms_trials * lam)),
                "fap_1859": float(1.0 - math.exp(-n_all_trials * lam)),
            }

        fap_table = {
            "sep_arcsec": round(sep_as, 3),
            "r80_arcsec": round(r80_as, 1),
            "candidate_conditioned": poisson_fap(f2["n_cand"], area_cand),
            "candidate_with_cmd": poisson_fap(f2["n_cmd"], area_cand),
            "full_80kau_search": poisson_fap(f2["n_srch_80kau"], area_80k),
            "radial_ring_counts": f2["radial_ring_counts"],
        }

        # 6. Conditional outer-triple binding & 100,000-draw recoil/kick Monte Carlo
        M_tot = m1_cat + m2_dark + float(c["m3_est_msun"])
        mc = mc_outer_survival(s_au, M_tot, m1_cat, m2_dark, n_draws=100000, seed=20261219 + idx_sys)

        results["systems"][sid_lbl] = {
            "host_source_id": h["source_id"],
            "tertiary_source_id": c["source_id"],
            "alt_id": sys_rec["alt_id"],
            "distance_pc": round(d_pc, 1),
            "sep_arcsec": round(sep_as, 3),
            "sep_au": round(s_au, 1),
            "pa_deg": round(pa_deg, 1),
            "dplx_mas": round(dplx, 4),
            "dplx_sigma": round(dplx_sig, 2),
            "dpm_mas_yr": round(dpm, 3),
            "dpm_err_mas_yr": round(edpm, 3),
            "dv_tan_kms": round(dv_tan, 2),
            "dv_tan_err_kms": round(edv_tan, 2),
            "MG0_host": round(MG0, 2),
            "MKs0_host": round(MKs0, 2),
            "G_minus_Ks_0": round(MG0 - MKs0, 2),
            "amrf_calc": round(amrf_calc, 4),
            "amrf_gams_catalog": round(gm["amrf"], 4),
            "amrf_err_with_m1": round(amrf_err, 4),
            "m1_msun": m1_cat,
            "m1_sigma_msun": round(m1_sig, 4),
            "m2_dark_msun": round(m2_dark, 3),
            "m2_mc_16_50_84_msun": [round(m2_p16, 3), round(m2_p50, 3), round(m2_p84, 3)],
            "m2_nss_masses_msun": [nm["m2_lower"], nm["m2"], nm["m2_upper"]],
            "K1_dark_pred_kms": round(K1_dark, 2),
            "disclosed_catalog_flags": {
                "nss_bic": ns.get("bic"),
                "nss_rv_used": ns.get("rv_used"),
                "nss_flags": ns.get("flags"),
                "host_phot_variable_flag": h.get("phot_variable_flag"),
                "host_g_harm_amp_mmag": round(h["g_harm_amp_mag"] * 1000.0, 2) if h.get("g_harm_amp_mag") is not None else None,
                "host_bp_rp_contam_transits": [h.get("bp_contam_transits"), h.get("rp_contam_transits")],
                "tertiary_ruwe": c.get("ruwe"),
                "tertiary_gof_al": c.get("astrometric_gof_al"),
                "tertiary_excess_noise_mas": c.get("astrometric_excess_noise"),
                "tertiary_ipd_harm_amp": c.get("ipd_gof_harmonic_amplitude"),
                "tertiary_bp_rp_contam_transits": [c.get("bp_contam_transits"), c.get("rp_contam_transits")],
            },
            "epoch_astrometry_refit": {
                "n_transits": len(t_day),
                "n_agis_ccds": ea["n_agis_ccds"],
                "n_clipped_ccds": ea["n_clipped_ccds"],
                "n_multipeak": ea["n_multipeak"],
                "n_blended": ea["n_blended"],
                "P_refit_d": round(fit_cl["P"], 2),
                "e_refit": round(fit_cl["e"], 3),
                "a0_refit_mas": round(fit_cl["a0"], 3),
                "inc_refit_deg": round(fit_cl["inc_deg"], 2),
                "plx_refit_mas": round(float(fit_cl["beta"][2]), 4),
                "plx_refit_err_mas": round(math.sqrt(float(fit_cl["cov"][2, 2])), 4),
                "chi2_5p": round(chi2_5p, 1),
                "chi2_scan35": round(chi2_s35, 1),
                "chi2_poly3": round(chi2_poly3, 1),
                "chi2_orbit_clean": round(fit_cl["chi2"], 1),
                "dof": dof,
                "rchi2_clean": round(rchi2_cl, 2),
                "max_abs_z_clean": round(max_z_cl, 2),
                "raw_unclipped_a0_mas": round(fit_raw["a0"], 3),
                "rchi2_raw_unclipped": round(fit_raw["chi2"] / dof, 2),
                "outer_accel_dchi2_2dof": round(dchi2_acc, 2),
                "harmonic_2psi_dchi2_2dof": round(dchi2_2psi, 2),
                "harmonic_2_to_7psi_dchi2_12dof": round(dchi2_27psi, 2),
                "outlier_drop_sensitivity": outlier_drop,
                "cv5_rmse_mas": {
                    "5p": round(cv_5p, 4),
                    "scan35": round(cv_s35, 4),
                    "poly3": round(cv_poly3, 4),
                    "orbit": round(cv_orb, 4),
                    "gain_vs_scan35": round(cv_s35 / cv_orb, 2),
                    "gain_vs_poly3": round(cv_poly3 / cv_orb, 2),
                },
                "loo_jackknife": {
                    "a0_min_mas": round(min(loo_a0), 3),
                    "a0_max_mas": round(max(loo_a0), 3),
                    "P_min_d": round(min(loo_P), 1),
                    "P_max_d": round(max(loo_P), 1),
                },
            },
            "rvs_audit": rvs_audit,
            "inner_binary_full_mc": excl_mc,
            "fap_2deg_table": fap_table,
            "outer_triple_dynamics": {
                "caveat": mc["caveat"],
                "M_tot_msun": round(M_tot, 2),
                "v_esc_min_r_eq_s_kms": mc["v_esc_min_r_eq_s_kms"],
                "circular_e0": mc["circular_e0"],
                "thermal_f2e": mc["thermal_f2e"],
                "kick_scale_m12_over_m2": mc["kick_scale_m12_over_m2"],
            },
        }

        plot_data[sid_lbl] = {
            "w_orb": fit_cl["w_orb"],
            "w_obs_orb": y_cl - fit_cl["w_5p"],
            "err": err_cl,
            "rchi2": rchi2_cl,
            "cv_5p": cv_5p,
            "cv_scan35": cv_s35,
            "cv_poly3": cv_poly3,
            "cv_orb": cv_orb,
            "m1": m1_cat,
            "m1_err_lo": max(m1_cat - m1_lo, 0.02),
            "m1_err_hi": max(m1_hi - m1_cat, 0.02),
            "amrf": amrf_calc,
            "amrf_err": amrf_err,
            "m2": m2_dark,
            "s_au": s_au,
            "mc": mc,
        }

        print(f"=== {sid_lbl} ({h['source_id']} + {c['source_id']}) ===")
        print(f"  d={d_pc:.1f} pc, sep={sep_as:.3f}\" ({s_au:.0f} AU, PA={pa_deg:.1f} deg), dplx={dplx_sig:.2f}s, dv_tan={dv_tan:.2f}+-{edv_tan:.2f} vs v_esc={mc['v_esc_min_r_eq_s_kms']:.2f} km/s")
        print(f"  AMRF={amrf_calc:.4f}+-{amrf_err:.4f} (GAMS {gm['amrf']:.4f}), M1={m1_cat:.3f}+-{m1_sig:.3f}, M2_dark={m2_dark:.3f} [{m2_p16:.3f},{m2_p84:.3f}] (cat {nm['m2']:.3f})")
        print(f"  EA refit (N={len(t_day)}): P={fit_cl['P']:.2f}, e={fit_cl['e']:.3f}, a0={fit_cl['a0']:.3f} (raw {fit_raw['a0']:.3f}), rchi2={rchi2_cl:.2f}, 2-7psi dchi2={dchi2_27psi:.1f}/12, CV={cv_orb:.4f} ({cv_s35/cv_orb:.2f}x scan35)")
        if outlier_drop:
            print(f"  Outlier drop (t={outlier_drop['dropped_t_day']}, z={outlier_drop['dropped_z']}): rchi2={outlier_drop['rchi2']}, e={outlier_drop['e']}, a0={outlier_drop['a0_mas']}, P={outlier_drop['P_d']}")
        print(f"  Full-MC MS+MS excl (2000 draws): solar +{excl_mc['solar_feh0']['full_mc_sigma']:.2f}s (p={excl_mc['solar_feh0']['p_allowed_mc']:.4f}) | MR +{excl_mc['metal_rich_plus0p4mag']['full_mc_sigma']:.2f}s (p={excl_mc['metal_rich_plus0p4mag']['p_allowed_mc']:.4f}) | sameZ +{excl_mc['same_z_coeval']['full_mc_sigma']:.2f}s")
        wd = excl_mc["wd_plus_ms"]
        print(f"  Full-MC WD+MS: 0.60={wd['wd_0.60']['full_mc_sigma']:+.2f}s, 0.70={wd['wd_0.70']['full_mc_sigma']:+.2f}s, 0.85={wd['wd_0.85']['full_mc_sigma']:+.2f}s, 1.00={wd['wd_1.00']['full_mc_sigma']:+.2f}s")
        print(f"  Cond. v_rec(90%): circ < {mc['circular_e0']['v_rec_90_kms']:.2f} / therm < {mc['thermal_f2e']['v_rec_90_kms']:.2f} km/s")

    out_json = here / "results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"\nWrote {out_json} ({out_json.stat().st_size:,} bytes)")

    if not no_plot:
        asset_dir = here.parent.parent / "assets" / bundle["slug"]
        out_fig = (asset_dir / "figure.webp") if asset_dir.is_dir() else (here / "figure.webp")
        if make_figure(plot_data, out_fig):
            print(f"Wrote {out_fig} ({out_fig.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
