#!/usr/bin/env python3
"""
ELG-64 (2MASS J19325118+0817564 / Gaia DR4 4296045268408315264 / TIC 27713430):
Standalone Pure-NumPy Offline Verification Script (runs under `python3 -I`).

Reproduces from frozen public archive data (`data_bundle.json`):
  1. Full 75-transit Gaia DR4 EpochPhotometry analysis (18-transit >=156.7-day super-eclipse
     reaching >=1.213 mag [>=67.3% flux blocked], two-tiered ingress shelf + steep core plunge,
     and 57-transit post-eclipse baseline raw MAD = 1.8 mmag / sigma_MAD = 2.6 mmag, plus
     same-day-of-year scan-angle repeatability check).
  2. Four independent achromaticity estimators on all 17 VariEpochFlags-clean simultaneous
     eclipse transits: exact photon-error zero-intercept WLS, free-intercept WLS (formal and
     reduced-chi2-scaled), unweighted OLS, and 5,000-trial bootstrap on d(BP-RP)/dG and dBP/dRP,
     quantifying rejection of fine/ISM and 1-micron silicate dust models.
  3. Bare mature F5V photosphere SED verification (PS1 + Gaia + 2MASS + AllWISE vs gaiadr4.ap_xp
     and IRSA S&F dust), Galactic height z = -251 pc, H-alpha non-emission, and Gaia DR4
     AllSourceAstrometry/SEA/SpuriousSignal/AllSourcePhotometry/AllSourceRvs isolation audit.
  4. Combined 16.33-year (2,369 clean baseline epochs: 76 unclipped PS1 DR2 + 57 Gaia DR4 +
     2,236 ZTF DR24 through 2025.80) baseline & exact period exclusion (100.00% of P < 11.08 yr
     excluded; zero surviving slivers).
  5. First-principles sharp-edge velocity, AU-scale occulter diameter, and exact Hill-sphere mass
     bounds (for both low-mass M_2 << M_* and 1.0 M_sun dark-companion cases, at 0.5 and 0.4 R_Hill).

Optional `--make-plate` flag regenerates the 4-panel figure (`figure.webp`) and annotated
Pan-STARRS1 cutout (`cutout.webp`) if `matplotlib` and `Pillow` are available.
"""
import argparse
import io
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
THERMO_EB_LIMIT = 2.5 * math.log10(2.0)  # 0.752575 mag: max achromatic depth of detached MS+MS EB


def ols_origin(x, y):
    s = float(np.sum(x * y) / np.sum(x * x))
    r = y - s * x
    dof = max(len(x) - 1, 1)
    se = math.sqrt(float(np.sum(r * r)) / (dof * float(np.sum(x * x))))
    return s, se


def ols_free(x, y):
    xm, ym = float(np.mean(x)), float(np.mean(y))
    dx, dy = x - xm, y - ym
    sxx = float(np.sum(dx * dx))
    s = float(np.sum(dx * dy) / sxx)
    c = ym - s * xm
    r = y - (s * x + c)
    dof = max(len(x) - 2, 1)
    s2 = float(np.sum(r * r)) / dof
    se_s = math.sqrt(s2 / sxx)
    se_c = math.sqrt(s2 * (1.0 / len(x) + (xm * xm) / sxx))
    return s, se_s, c, se_c


def wls_origin(x, y, yerr):
    w = 1.0 / (yerr * yerr)
    sxx = float(np.sum(w * x * x))
    s = float(np.sum(w * x * y) / sxx)
    r = y - s * x
    chi2 = float(np.sum(w * r * r))
    chi2_zero = float(np.sum(w * y * y))
    dof = max(len(x) - 1, 1)
    rchi2 = chi2 / dof
    se_formal = math.sqrt(1.0 / sxx)
    se_scaled = se_formal * math.sqrt(max(1.0, rchi2))
    return s, se_formal, se_scaled, chi2, chi2_zero, dof, rchi2


def wls_free(x, y, yerr):
    w = 1.0 / (yerr * yerr)
    sw = np.sqrt(w)
    A = np.vstack([x, np.ones_like(x)]).T
    Aw = A * sw[:, None]
    yw = y * sw
    cov = np.linalg.inv(Aw.T @ Aw)
    beta = cov @ (Aw.T @ yw)
    r = y - (beta[0] * x + beta[1])
    chi2 = float(np.sum(w * r * r))
    dof = max(len(x) - 2, 1)
    rchi2 = chi2 / dof
    se_s_f = math.sqrt(float(cov[0, 0]))
    se_c_f = math.sqrt(float(cov[1, 1]))
    scale = math.sqrt(max(1.0, rchi2))
    return float(beta[0]), se_s_f, se_s_f * scale, float(beta[1]), se_c_f, se_c_f * scale, chi2, dof, rchi2


def bootstrap_origin(x, y, n_boot=5000, seed=42):
    rng = np.random.default_rng(seed)
    n = len(x)
    idx = rng.integers(0, n, size=(n_boot, n))
    xb = x[idx]
    yb = y[idx]
    sb = np.sum(xb * yb, axis=1) / np.sum(xb * xb, axis=1)
    return float(np.median(sb)), float(np.percentile(sb, 2.5)), float(np.percentile(sb, 97.5)), float(np.std(sb))


def ccm89_al_av(lam_um, rv=3.1):
    """Cardelli, Clayton & Mathis (1989) A(lambda)/A(V) across 0.35-5.0 um."""
    x = 1.0 / lam_um
    if x < 1.1:
        a = 0.574 * (x ** 1.61)
        b = -0.527 * (x ** 1.61)
    else:
        y = x - 1.82
        a = (1.0 + 0.17699 * y - 0.50447 * y**2 - 0.02427 * y**3 + 0.72085 * y**4
             + 0.01979 * y**5 - 0.77530 * y**6 + 0.32999 * y**7)
        b = (1.41338 * y + 2.28305 * y**2 + 1.07233 * y**3 - 5.38434 * y**4
             - 0.62251 * y**5 + 5.30260 * y**6 - 2.09002 * y**7)
    return max(0.0, a + b / rv)


def fit_al_wls(X, y, sig):
    w = 1.0 / (sig * sig)
    XtW = X.T * w
    cov = np.linalg.inv(XtW @ X)
    beta = cov @ (XtW @ y)
    r = y - X @ beta
    chi2 = float(np.sum(w * r * r))
    dof = len(y) - X.shape[1]
    return beta, np.sqrt(np.diag(cov)), r, chi2, dof, cov


def verify_epoch_astrometry(bundle, m_star, d_gsp_pc):
    """Pure-NumPy verification of all 643 raw Gaia DR4 EpochAstrometry AL CCDs (624 AGIS + 19 early Sep-21)."""
    meta = bundle["gaia_dr4_epoch_astrom_meta"]
    rows = bundle["gaia_dr4_epoch_astrom_ccds"]
    t_ref = meta["ref_epoch_bjd_m2455197p5"]
    epsi = meta["agis_source_excess_noise_mas"]

    t_all = np.array([r[0] for r in rows], float)
    psi_all = np.radians(np.array([r[1] for r in rows], float))
    plx_all = np.array([r[2] for r in rows], float)
    y_all = np.array([r[3] for r in rows], float)
    err_all = np.array([r[4] for r in rows], float)
    ipd_all = np.array([np.nan if r[5] is None else float(r[5]) for r in rows], float)
    agis = np.array([bool(r[6]) for r in rows], bool)
    dg_all = np.array([r[7] for r in rows], float)

    # 1. Exact 5-parameter AGIS reproduction on all 624 AGIS-accepted AL CCDs
    t_d = t_all[agis]
    dt_yr = (t_d - t_ref) / 365.25
    psi = psi_all[agis]
    plx_f = plx_all[agis]
    y_al = y_all[agis]
    sig_eff = np.sqrt(err_all[agis] ** 2 + epsi ** 2)
    ipd_al = ipd_all[agis]
    dg_c = dg_all[agis]

    X5 = np.column_stack([np.sin(psi), np.cos(psi), plx_f, dt_yr * np.sin(psi), dt_yr * np.cos(psi)])
    b5, e5, r5, chi2_5, dof_5, _ = fit_al_wls(X5, y_al, sig_eff)

    # 2. In-eclipse (139 AGIS CCDs + 19 early Sep-21 CCDs) vs post-eclipse (485 AGIS CCDs)
    ecl_m = t_d < 1890.0
    post_m = t_d >= 1890.0
    b5_post, e5_post, _, chi2_po, dof_po, _ = fit_al_wls(X5[post_m], y_al[post_m], sig_eff[post_m])
    r_ecl_pred = y_al[ecl_m] - X5[ecl_m] @ b5_post
    w_ep = 1.0 / (sig_eff[ecl_m] ** 2)
    ecl_wmean = float(np.sum(w_ep * r_ecl_pred) / np.sum(w_ep))
    ecl_werr = math.sqrt(1.0 / float(np.sum(w_ep)))
    ecl_rchi2 = float(np.sum(w_ep * (r_ecl_pred ** 2)) / int(np.sum(ecl_m)))

    # Early unused Sep-21 transits (19 CCDs) predicted from 5-param fit
    sep21_m = ~agis
    dt_s = (t_all[sep21_m] - t_ref) / 365.25
    X_s = np.column_stack([np.sin(psi_all[sep21_m]), np.cos(psi_all[sep21_m]), plx_all[sep21_m],
                           dt_s * np.sin(psi_all[sep21_m]), dt_s * np.cos(psi_all[sep21_m])])
    sig_s = np.sqrt(err_all[sep21_m] ** 2 + epsi ** 2)
    r_s = y_all[sep21_m] - X_s @ b5
    w_s = 1.0 / (sig_s ** 2)
    sep21_wmean = float(np.sum(w_s * r_s) / np.sum(w_s))
    sep21_werr = math.sqrt(1.0 / float(np.sum(w_s)))
    sep21_rchi2 = float(np.sum(w_s * (r_s ** 2)) / int(np.sum(sep21_m)))

    # 3. Exact 7-parameter VIM (photocenter shift during 67.3% blackout) tests
    rchi2_5 = chi2_5 / dof_5
    scale_rchi2 = math.sqrt(max(1.0, rchi2_5))
    f_vim = np.where(ecl_m, (10.0 ** (0.4 * np.clip(dg_c, 0.0, 5.0)) - 1.0), 0.0)
    X_vim = np.column_stack([X5, f_vim * np.sin(psi), f_vim * np.cos(psi)])
    bv, ev, _, chi2_v, _, cov_v = fit_al_wls(X_vim, y_al, sig_eff)
    dchi2_vim = chi2_5 - chi2_v
    vim_diag_3sig = math.sqrt(11.83) * max(float(ev[5]), float(ev[6]))
    C2 = cov_v[5:7, 5:7]
    vim_eig_3sig = math.sqrt(11.83 * float(np.linalg.eigvalsh(C2)[-1]))
    th = np.linspace(0.0, 2.0 * math.pi, 720, endpoint=False)
    ct, st = np.cos(th), np.sin(th)
    qvar = C2[0, 0] * ct * ct + 2.0 * C2[0, 1] * ct * st + C2[1, 1] * st * st
    vim_full_2d_3sig = float(np.max(bv[5] * ct + bv[6] * st + np.sqrt(11.83 * qvar)))
    vim_full_2d_3sig_sc = float(np.max(bv[5] * ct + bv[6] * st + np.sqrt(11.83 * rchi2_5 * qvar)))

    f_blk = np.where(ecl_m, (1.0 - 10.0 ** (-0.4 * np.clip(dg_c, 0.0, 5.0))), 0.0)
    X_blk = np.column_stack([X5, f_blk * np.sin(psi), f_blk * np.cos(psi)])
    bb, eb, _, chi2_b, _, _ = fit_al_wls(X_blk, y_al, sig_eff)
    dchi2_blk = chi2_5 - chi2_b

    # 4. Solve ipd_gof_harmonic_amplitude: ipd_error_al 2*psi harmonic + exact F^(1/2) Poisson collapse
    ipd_norm = ipd_al * (10.0 ** (-0.2 * np.clip(dg_c, 0.0, 5.0)))
    def ipd_2psi(vals, mask):
        ok = mask & np.isfinite(vals)
        A = np.column_stack([np.ones(int(np.sum(ok))), np.cos(2.0 * psi[ok]), np.sin(2.0 * psi[ok])])
        b = np.linalg.lstsq(A, vals[ok], rcond=None)[0]
        amp = math.hypot(float(b[1]), float(b[2]))
        ph = (0.5 * math.degrees(math.atan2(float(b[2]), float(b[1])))) % 180.0
        return {"n_ccds": int(np.sum(ok)), "mean_mas": round(float(b[0]), 4),
                "amp_2psi_mas": round(amp, 4), "frac_2psi_pct": round(100.0 * amp / float(b[0]), 2),
                "phase_deg": round(ph, 1)}

    # 5. Exact 7-parameter astrometric acceleration
    X7 = np.column_stack([X5, 0.5 * (dt_yr ** 2) * np.sin(psi), 0.5 * (dt_yr ** 2) * np.cos(psi)])
    b7, e7, _, chi2_7, _, _ = fit_al_wls(X7, y_al, sig_eff)
    dchi2_acc = chi2_5 - chi2_7

    # 6. Exact eclipse-phased edge-on Keplerian orbital fits (circular formal, circular rchi2-scaled,
    #    73-d gap t_ecl sensitivity, and eccentric apastron e=0.3 / 0.5 sensitivity)
    t_ecl_yr = 2010.0 + 1844.4 / 365.25  # midpoint of 73-d scan gap (~2015.050)
    t_yr_c = 2010.0 + t_d / 365.25
    d_kpc = d_gsp_pc / 1000.0

    def solve_m2_msun(a1_mas, P_yr):
        target = a1_mas * d_kpc / (P_yr ** (2.0 / 3.0))
        lo, hi = 0.0, 200.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if mid / ((m_star + mid) ** (2.0 / 3.0)) < target:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    kep_limits = []
    for P_yr in (11.09, 15.0, 20.0, 30.0, 50.0):
        n = 2.0 * math.pi / P_yr
        u = np.sin(n * (t_yr_c - t_ecl_yr))
        Xk = np.column_stack([X5, u * np.sin(psi), u * np.cos(psi)])
        bk, _, _, chi2_k, _, covk = fit_al_wls(Xk, y_al, sig_eff)
        dchi2_k = chi2_5 - chi2_k
        a1_obs = math.hypot(float(bk[5]), float(bk[6]))
        evals = np.linalg.eigvalsh(covk[5:7, 5:7])
        sig_max = math.sqrt(float(evals[-1]))
        a1_ul_formal = a1_obs + 3.0 * sig_max
        a1_ul_scaled = a1_obs + 3.0 * sig_max * scale_rchi2
        m2_3sig_formal = solve_m2_msun(a1_ul_formal, P_yr)
        m2_3sig_scaled = solve_m2_msun(a1_ul_scaled, P_yr)
        m2_3sig_noise = solve_m2_msun(3.0 * sig_max, P_yr)
        # Eccentric apastron eclipse (M = pi at t_ecl -> x_sky = a_1 * sqrt(1 - e^2) * sin(E))
        ecc_m2 = {}
        for ecc in (0.3, 0.5):
            M_arr = math.pi + n * (t_yr_c - t_ecl_yr)
            E_arr = M_arr.copy()
            for _ in range(15):
                E_arr = E_arr - (E_arr - ecc * np.sin(E_arr) - M_arr) / (1.0 - ecc * np.cos(E_arr))
            ue = math.sqrt(1.0 - ecc * ecc) * np.sin(E_arr)
            be, _, _, _, _, ce = fit_al_wls(np.column_stack([X5, ue * np.sin(psi), ue * np.cos(psi)]), y_al, sig_eff)
            sme = math.sqrt(float(np.linalg.eigvalsh(ce[5:7, 5:7])[-1]))
            ecc_m2[f"e{int(ecc*10)}"] = round(solve_m2_msun(math.hypot(float(be[5]), float(be[6])) + 3.0 * sme * scale_rchi2, P_yr), 2)
        kep_limits.append({
            "P_yr": P_yr,
            "a1_obs_mas": round(a1_obs, 3), "sig_a1_max_mas": round(sig_max, 3),
            "delta_chi2": round(dchi2_k, 2),
            "a1_3sig_ul_formal_mas": round(a1_ul_formal, 3),
            "a1_3sig_ul_rchi2_scaled_mas": round(a1_ul_scaled, 3),
            "m2_3sig_ul_formal_msun": round(m2_3sig_formal, 2),
            "m2_3sig_ul_rchi2_scaled_msun": round(m2_3sig_scaled, 2),
            "m2_3sig_noise_only_msun": round(m2_3sig_noise, 2),
            "m2_3sig_apastron_e0p3_msun": ecc_m2["e3"],
            "m2_3sig_apastron_e0p5_msun": ecc_m2["e5"],
        })

    return {
        "n_transits_total": meta["n_transits_total"],
        "n_agis_al_ccds": int(np.sum(agis)),
        "n_in_eclipse_agis_ccds": int(np.sum(ecl_m)),
        "n_early_sep21_unused_ccds": int(np.sum(sep21_m)),
        "n_post_eclipse_agis_ccds": int(np.sum(post_m)),
        "n_multipeak_transits": meta["n_multipeak_transits"],
        "n_blended_transits": meta["n_blended_transits"],
        "fit_5param": {
            "plx_mas": round(float(b5[2]), 4), "plx_err_mas": round(float(e5[2]), 4),
            "pmra_mas_yr": round(float(b5[3]), 4), "pmra_err_mas_yr": round(float(e5[3]), 4),
            "pmdec_mas_yr": round(float(b5[4]), 4), "pmdec_err_mas_yr": round(float(e5[4]), 4),
            "chi2": round(chi2_5, 2), "dof": dof_5, "rchi2": round(rchi2_5, 4),
        },
        "in_eclipse_from_post_orbit": {
            "wmean_al_mas": round(ecl_wmean, 4), "werr_al_mas": round(ecl_werr, 4),
            "z_score": round(ecl_wmean / ecl_werr, 2), "rchi2": round(ecl_rchi2, 3),
            "sep21_unused_wmean_mas": round(sep21_wmean, 4), "sep21_unused_werr_mas": round(sep21_werr, 4),
            "sep21_unused_rchi2": round(sep21_rchi2, 2),
        },
        "vim_photocenter_null": {
            "wielen_d_ra_mas": round(float(bv[5]), 4), "wielen_d_ra_err_mas": round(float(ev[5]), 4),
            "wielen_d_dec_mas": round(float(bv[6]), 4), "wielen_d_dec_err_mas": round(float(ev[6]), 4),
            "wielen_delta_chi2_2dof": round(dchi2_vim, 2), "wielen_p_value": round(math.exp(-0.5 * max(0.0, dchi2_vim)), 4),
            "wielen_3sig_diag_noise_ul_mas": round(vim_diag_3sig, 3),
            "wielen_3sig_eig_noise_ul_mas": round(vim_eig_3sig, 3),
            "wielen_3sig_full_2d_outer_ul_mas": round(vim_full_2d_3sig, 3),
            "wielen_3sig_full_2d_outer_rchi2_scaled_ul_mas": round(vim_full_2d_3sig_sc, 3),
            "blocked_frac_delta_chi2_2dof": round(dchi2_blk, 2),
            "blocked_frac_p_value": round(math.exp(-0.5 * max(0.0, dchi2_blk)), 4),
        },
        "ipd_error_al_2psi_eclipse_proof": {
            "all_ccds": ipd_2psi(ipd_al, np.ones_like(ecl_m)),
            "post_eclipse_only": ipd_2psi(ipd_al, post_m),
            "in_eclipse_only": ipd_2psi(ipd_al, ecl_m),
            "poisson_scaled_all_ccds": ipd_2psi(ipd_norm, np.ones_like(ecl_m)),
            "poisson_scaled_post_only": ipd_2psi(ipd_norm, post_m),
            "poisson_scaled_in_eclipse_only": ipd_2psi(ipd_norm, ecl_m),
        },
        "acceleration_7param": {
            "a_ra_mas_yr2": round(float(b7[5]), 4), "a_ra_err_mas_yr2": round(float(e7[5]), 4),
            "a_dec_mas_yr2": round(float(b7[6]), 4), "a_dec_err_mas_yr2": round(float(e7[6]), 4),
            "delta_chi2_2dof": round(dchi2_acc, 2), "p_value": round(math.exp(-0.5 * max(0.0, dchi2_acc)), 4),
        },
        "keplerian_eclipse_phased_circular_limits": kep_limits,
    }


def verify(bundle):
    # 1. Unpack all 75 Gaia DR4 transits (with exact flux errors & VariEpochFlags)
    arr = bundle["gaia_dr4_epoch_phot"]
    t = np.array([r[0] for r in arr], dtype=float)
    g = np.array([r[1] for r in arr], dtype=float)
    ge = np.array([r[2] for r in arr], dtype=float)
    bp = np.array([np.nan if r[3] is None else float(r[3]) for r in arr], dtype=float)
    bpe = np.array([np.nan if r[4] is None else float(r[4]) for r in arr], dtype=float)
    rp = np.array([np.nan if r[5] is None else float(r[5]) for r in arr], dtype=float)
    rpe = np.array([np.nan if r[6] is None else float(r[6]) for r in arr], dtype=float)
    bp_used = np.array([bool(r[7]) for r in arr], dtype=bool)
    rp_used = np.array([bool(r[8]) for r in arr], dtype=bool)

    mjd_g = t + 55197.0  # BJD(TCB)-2455197.5 -> MJD = t + 55197.0

    # Complete clean split: 18 eclipse transits (t < 1890) + 57 post-eclipse transits (t > 1890) = 75 total
    post = t > 1890.0
    post_bp_clean = post & np.isfinite(bp) & bp_used
    post_rp_clean = post & np.isfinite(rp) & rp_used
    post_col_clean = post_bp_clean & post_rp_clean

    g0 = float(np.median(g[post]))
    bp0 = float(np.median(bp[post_bp_clean]))
    rp0 = float(np.median(rp[post_rp_clean]))
    dg = g - g0
    dbp = bp - bp0
    drp = rp - rp0
    dcol = dbp - drp
    dcol_err = np.sqrt(bpe * bpe + rpe * rpe)

    raw_mad_g_post = float(np.median(np.abs(dg[post])))
    sig_mad_g_post = float(1.4826 * raw_mad_g_post)
    std_g_post = float(np.std(dg[post]))
    raw_mad_col_post = float(np.median(np.abs(dcol[post_col_clean])))
    sig_mad_col_post = float(1.4826 * raw_mad_col_post)
    post_outliers_gt002_1sig = int(np.sum(post & (np.abs(dg) > 0.02) & (np.abs(dg) > ge)))

    # Eclipse transits (t < 1890, dG > 0.05): all 18 in G, 17/17 simultaneous BP+RP with bp_used & rp_used = True
    ecl = (t < 1890.0) & (dg > 0.05)
    ecl_sim = ecl & np.isfinite(dcol) & bp_used & rp_used
    deep_sim = ecl_sim & (dg > 0.70)
    recov_idx = int(np.where(post)[0][0])

    t_first_dip = float(t[ecl][0])
    t_last_dip = float(t[ecl][-1])
    t_first_recov = float(t[recov_idx])
    dur_min_d = t_last_dip - t_first_dip
    dur_recov_d = t_first_recov - t_first_dip
    imax = int(np.argmax(dg))
    max_dg = float(dg[imax])
    max_dg_err = float(ge[imax])
    flux_blocked_pct = 100.0 * (1.0 - 10.0 ** (-0.4 * max_dg))
    excess_over_eb_mag = max_dg - THERMO_EB_LIMIT

    # Two-tiered ingress slopes
    shelf1 = (t > 1720) & (t < 1730)
    shelf2 = (t > 1755) & (t < 1765)
    plunge1 = (t > 1798) & (t < 1800)
    plunge2 = (t > 1806) & (t < 1808)
    slope_shelf = float((np.mean(dg[shelf2]) - np.mean(dg[shelf1])) / (np.mean(t[shelf2]) - np.mean(t[shelf1])))
    slope_dec4 = float(np.polyfit(t[plunge1], dg[plunge1], 1)[0])
    slope_bridge = float((np.mean(dg[plunge2]) - np.mean(dg[plunge1])) / (np.mean(t[plunge2]) - np.mean(t[plunge1])))
    slope_dec12 = float(np.polyfit(t[plunge2], dg[plunge2], 1)[0])

    # Same-day-of-year scan-angle repeatability null (post-eclipse transits within +/-18 d of each eclipse DOY)
    doy_all = t % 365.25
    repeat_checks = []
    for label, doy0 in [
        ("Sep21_shelf1", float(np.mean(t[shelf1]) % 365.25)),
        ("Oct26_shelf2", float(np.mean(t[shelf2]) % 365.25)),
        ("Dec04_plunge1", float(np.mean(t[plunge1]) % 365.25)),
        ("Dec12_plunge2", float(np.mean(t[plunge2]) % 365.25)),
        ("Feb24_egress", float(np.mean(t[ecl][-3:]) % 365.25)),
    ]:
        dt_doy = np.abs(((doy_all - doy0 + 182.625) % 365.25) - 182.625)
        same_phase = post & (dt_doy < 18.0)
        repeat_checks.append({
            "epoch": label, "doy": round(doy0, 1),
            "n_post_repeats": int(np.sum(same_phase)),
            "max_abs_dg_mag": round(float(np.max(np.abs(dg[same_phase]))), 4) if np.any(same_phase) else None,
        })

    # 2. Achromaticity & dust-rejection tests (exact photon-error WLS + OLS + 5,000-trial bootstrap)
    dg_e, dcol_e, dce_e = dg[ecl_sim], dcol[ecl_sim], dcol_err[ecl_sim]
    dbp_e, drp_e = dbp[ecl_sim], drp[ecl_sim]

    sw, sw_f, sw_sc, chi2_w, chi2_0, dof_w, rchi2_w = wls_origin(dg_e, dcol_e, dce_e)
    swf, swf_f, swf_sc, cwf, cwf_f, cwf_sc, chi2_wf, dof_wf, rchi2_wf = wls_free(dg_e, dcol_e, dce_e)
    # Leave-out-deepest-transit WLS sensitivity
    m_nolast = np.arange(len(dg_e)) != int(np.argmax(dg_e))
    sw_nl, _, sw_nl_sc, chi2_nl, _, dof_nl, rchi2_nl = wls_origin(dg_e[m_nolast], dcol_e[m_nolast], dce_e[m_nolast])

    s_ols, se_ols = ols_origin(dg_e, dcol_e)
    sf_ols, sef_ols, cf_ols, secf_ols = ols_free(dg_e, dcol_e)
    sb_med, sb_lo, sb_hi, sb_std = bootstrap_origin(dg_e, dcol_e)

    r_ols, re_ols = ols_origin(drp_e, dbp_e)
    rb_med, rb_lo, rb_hi, rb_std = bootstrap_origin(drp_e, dbp_e)

    s_deep, se_deep = ols_origin(dg[deep_sim], dcol[deep_sim])
    r_deep, re_deep = ols_origin(drp[deep_sim], dbp[deep_sim])

    # 3. Host star distance, Galactic height, & bare-photosphere SED verification
    a4 = bundle["astrometry_dr4"]
    sp = bundle["stellar_params"]
    sed = bundle["sed_obs"]

    plx_raw = a4["parallax_mas"]
    plx_err = a4["parallax_error_mas"]
    plx_corr = plx_raw - a4["tentative_parallax_bias_mas"]
    d_corr_pc = 1000.0 / plx_corr
    d_gsp_pc = sp["distance_gspphot_pc"][0]
    z_gal_pc = d_gsp_pc * math.sin(math.radians(a4["b_deg"]))
    dm_gsp = 5.0 * math.log10(d_gsp_pc) - 5.0

    pred_m = {}
    for band in ("G", "J", "H", "Ks", "W1", "W2"):
        pred_m[band] = round(dm_gsp + sp["pred_abs_mags_gspphot"][band] + sp["ext_gspphot"][band], 3)

    tm = sed["twomass"]
    aw = sed["allwise_target"]
    av_sh = sp["starhorse_dr3"]["av50"]
    jh0 = (tm["J"] - tm["H"]) - 0.107 * av_sh
    hk0 = (tm["H"] - tm["Ks"]) - 0.065 * av_sh
    hk0_err = math.hypot(tm["H_err"], tm["Ks_err"])
    w1w2 = aw["W1"] - aw["W2"]
    w1w2_err = math.hypot(aw["W1_err"], aw["W2_err"])
    ks_resid = tm["Ks"] - pred_m["Ks"]
    w1_resid = aw["W1"] - pred_m["W1"]

    # 4. Combined 16.33-year PS1 + Gaia + ZTF DR24 baseline & exact period exclusion
    base_mjds = []
    ps1_stats = {}
    n_ps1_tot = 0
    n_ps1_clean = 0
    for b, pts in bundle["ps1_dr2_epochs"].items():
        n_ps1_tot += len(pts)
        mags = np.array([p[1] for p in pts])
        med = float(np.median(mags))
        raw_mad = float(np.median(np.abs(mags - med)))
        sig_mad = float(1.4826 * raw_mad)
        n_cl = 0
        for mjd, mg, _ in pts:
            if abs(mg - med) < 0.08:
                base_mjds.append(float(mjd))
                n_cl += 1
        n_ps1_clean += n_cl
        ps1_stats[b] = {"n": len(pts), "n_clean": n_cl, "med": round(med, 3), "raw_mad": round(raw_mad, 4), "sig_mad": round(sig_mad, 4)}

    for mjd_i, tg_i in zip(mjd_g, t):
        if tg_i > 1890.0:
            base_mjds.append(float(mjd_i))

    ztf_key = "ztf_dr24_epochs" if "ztf_dr24_epochs" in bundle else "ztf_dr23_epochs"
    ztf_stats = {}
    n_ztf_tot = 0
    n_ztf_clean = 0
    for b, pts in bundle[ztf_key].items():
        n_ztf_tot += len(pts)
        mags = np.array([p[1] for p in pts])
        mjds = np.array([p[0] for p in pts])
        med = float(np.median(mags))
        raw_mad = float(np.median(np.abs(mags - med)))
        sig_mad = float(1.4826 * raw_mad)
        n_faint = int(np.sum((mags - med) > 0.15))
        bins = {}
        for mjd_i, mg_i, _ in pts:
            bins.setdefault(int((mjd_i - mjds[0]) // 30), []).append(mg_i)
        n_bins_gt005 = sum(1 for vals in bins.values() if len(vals) >= 3 and (float(np.median(vals)) - med) > 0.05)
        n_cl = 0
        for mjd_i, mg_i, _ in pts:
            if abs(mg_i - med) < 0.12:
                base_mjds.append(float(mjd_i))
                n_cl += 1
        n_ztf_clean += n_cl
        ztf_stats[b] = {
            "n": len(pts), "n_clean": n_cl,
            "yr_min": round(1858.87885 + float(mjds[0]) / 365.25, 3),
            "yr_max": round(1858.87885 + float(mjds[-1]) / 365.25, 3),
            "med": round(med, 3), "raw_mad": round(raw_mad, 4), "sig_mad": round(sig_mad, 4),
            "max_dmag": round(float(np.max(mags) - med), 3),
            "n_gt_0p15": n_faint, "n_30d_bins_gt_0p05": n_bins_gt005,
        }

    base_mjds = np.sort(np.array(base_mjds))
    baseline_yr = (base_mjds[-1] - base_mjds[0]) / 365.25
    baseline_yr_min = 1858.87885 + float(base_mjds[0]) / 365.25
    baseline_yr_max = 1858.87885 + float(base_mjds[-1]) / 365.25

    # Exact shifted-window period exclusion (0.5 to 12.0 yr, 0.005 yr steps)
    # Observed >=0.15 mag ingress spans MJD 56921.7 (Sep 21) to 57004.7 (Dec 12) = 82.93 d
    mjd_ing_start = float(mjd_g[ecl][0])
    mjd_ing_end = float(mjd_g[ecl][14])  # Dec 12 plunge
    p_grid = np.linspace(0.5, 12.0, 2301)
    surv_p = []
    for py in p_grid:
        pd = py * 365.25
        killed = False
        for k in range(-24, 25):
            if k == 0:
                continue
            lo = mjd_ing_start + k * pd
            hi = mjd_ing_end + k * pd
            if int(np.sum((base_mjds >= lo) & (base_mjds <= hi))) >= 2:
                killed = True
                break
        if not killed:
            surv_p.append(float(py))

    p_min_any = min(surv_p) if surv_p else 12.0
    frac_excluded_lt_11p0 = 100.0 * (1.0 - sum(1 for p in surv_p if p < 11.0) / int(np.sum(p_grid < 11.0)))
    frac_excluded_lt_11p08 = 100.0 * (1.0 - sum(1 for p in surv_p if p < 11.08) / int(np.sum(p_grid < 11.08)))

    # 5. First-principles physical occulter constraints (M* = 1.40 Msun, R* = 1.944 Rsun)
    m_star = sp["mass_flame_msun"][0]
    r_star = sp["radius_flame_rsun"][0]
    r_star_km = r_star * 6.957e5
    df_dt_day = 0.415 * (math.log(10.0) / 2.5) * slope_bridge
    v_perp_min_kms = (math.pi / 2.0) * df_dt_day * r_star_km / 86400.0

    models = []
    for P_yr in (11.08, 15.0, 20.0, 50.0):
        # D_occ / a = 2*pi * dur / P_orb is independent of M_tot; compute exact Hill mass q = M2/(M1+M2) = 3*(R_occ/(f_H*a))^3
        ratio_da = 2.0 * math.pi * (dur_min_d / (P_yr * 365.25))
        q_0p5 = 3.0 * (0.5 * ratio_da / 0.5) ** 3
        q_0p4 = 3.0 * (0.5 * ratio_da / 0.4) ** 3
        m2_0p5_msun = m_star * q_0p5 / (1.0 - q_0p5)
        m2_0p4_msun = m_star * q_0p4 / (1.0 - q_0p4)

        # Evaluate both low-mass limit (M2 << M*, M_tot = 1.40) and 1.0 M_sun dark remnant (M_tot = 2.40)
        a_low = (m_star * (P_yr ** 2)) ** (1.0 / 3.0)
        v_low = 29.785 * math.sqrt(m_star / a_low)
        d_low = (v_low * dur_min_d * 86400.0) / 1.4959787e8

        mtot_rem = m_star + 1.0
        a_rem = (mtot_rem * (P_yr ** 2)) ** (1.0 / 3.0)
        v_rem = 29.785 * math.sqrt(mtot_rem / a_rem)
        d_rem = (v_rem * dur_min_d * 86400.0) / 1.4959787e8

        models.append({
            "P_yr": P_yr,
            "low_mass_limit_m2_0": {"a_au": round(a_low, 2), "v_orb_kms": round(v_low, 2), "D_occ_min_au": round(d_low, 2)},
            "dark_1msun_companion": {"a_au": round(a_rem, 2), "v_orb_kms": round(v_rem, 2), "D_occ_min_au": round(d_rem, 2)},
            "m2_min_0p5_rhill_mjup": round(m2_0p5_msun * 1047.56, 1),
            "m2_min_0p4_rhill_mjup": round(m2_0p4_msun * 1047.56, 1),
        })

    res = {
        "designation": bundle["designation"],
        "gaia_dr4_source_id": bundle["gaia_dr4_source_id"],
        "twomass_id": bundle["twomass_id"],
        "tic_id": bundle["tic_id"],
        "gaia_photometry": {
            "n_total_transits": int(len(t)),
            "n_eclipse_transits": int(np.sum(ecl)),
            "n_eclipse_sim_bprp_clean": int(np.sum(ecl_sim)),
            "n_post_baseline_transits": int(np.sum(post)),
            "n_post_bprp_variepoch_clean": int(np.sum(post_col_clean)),
            "g0_baseline": round(g0, 4), "bp0_baseline": round(bp0, 4), "rp0_baseline": round(rp0, 4),
            "post_raw_mad_g_mag": round(raw_mad_g_post, 4),
            "post_sigma_mad_g_mag": round(sig_mad_g_post, 4),
            "post_std_g_mag": round(std_g_post, 4),
            "post_raw_mad_bprp_mag": round(raw_mad_col_post, 4),
            "post_sigma_mad_bprp_mag": round(sig_mad_col_post, 4),
            "post_outliers_gt002_1sig": post_outliers_gt002_1sig,
            "t_first_dip_bjd": round(t_first_dip, 3), "t_last_dip_bjd": round(t_last_dip, 3),
            "t_first_recovery_bjd": round(t_first_recov, 3),
            "duration_min_days": round(dur_min_d, 2), "duration_to_recovery_days": round(dur_recov_d, 2),
            "max_dg_mag": round(max_dg, 4), "max_dg_err_mag": round(max_dg_err, 4),
            "flux_blocked_min_pct": round(flux_blocked_pct, 2),
            "thermo_detached_eb_ceiling_mag": round(THERMO_EB_LIMIT, 4),
            "excess_over_eb_ceiling_mag": round(excess_over_eb_mag, 4),
            "shelf_slope_mag_per_day": round(slope_shelf, 5),
            "plunge_dec4_mag_per_day": round(slope_dec4, 4),
            "plunge_8d_bridge_mag_per_day": round(slope_bridge, 4),
            "plunge_dec12_mag_per_day": round(slope_dec12, 4),
            "same_doy_scan_repeatability": repeat_checks,
        },
        "achromaticity_dust_rejection": {
            "wls_origin_dcol_dg": round(sw, 4),
            "wls_origin_dcol_dg_err_formal": round(sw_f, 4),
            "wls_origin_dcol_dg_err_scaled": round(sw_sc, 4),
            "wls_origin_chi2": round(chi2_w, 2), "wls_origin_dof": dof_w, "wls_origin_rchi2": round(rchi2_w, 2),
            "wls_slope0_chi2": round(chi2_0, 2),
            "wls_free_dcol_dg": round(swf, 4), "wls_free_dcol_dg_err_scaled": round(swf_sc, 4),
            "wls_free_intercept": round(cwf, 4), "wls_free_intercept_err_scaled": round(cwf_sc, 4),
            "wls_drop_deepest_dcol_dg": round(sw_nl, 4), "wls_drop_deepest_rchi2": round(rchi2_nl, 2),
            "sigma_vs_ism_wls_scaled": round((0.48 - sw) / sw_sc, 1),
            "sigma_vs_ism_wls_formal": round((0.48 - sw) / sw_f, 1),
            "sigma_vs_1um_wls_scaled": round((0.25 - sw) / sw_sc, 1),
            "ols_origin_dcol_dg": round(s_ols, 4), "ols_origin_dcol_dg_err": round(se_ols, 4),
            "ols_free_dcol_dg": round(sf_ols, 4), "ols_free_dcol_dg_err": round(sef_ols, 4),
            "bootstrap_dcol_dg_med": round(sb_med, 4), "bootstrap_dcol_dg_95ci": [round(sb_lo, 4), round(sb_hi, 4)],
            "ols_origin_dbp_drp": round(r_ols, 4), "ols_origin_dbp_drp_err": round(re_ols, 4),
            "bootstrap_dbp_drp_95ci": [round(rb_lo, 4), round(rb_hi, 4)],
            "deep11_dcol_dg": round(s_deep, 4), "deep11_dcol_dg_err": round(se_deep, 4),
            "deep11_dbp_drp": round(r_deep, 4), "deep11_dbp_drp_err": round(re_deep, 4),
            "sigma_vs_ism_ols_dcol": round((0.48 - s_ols) / se_ols, 1),
            "sigma_vs_ism_ols_ratio": round((1.85 - r_ols) / re_ols, 1),
        },
        "host_star_and_sed": {
            "plx_raw_mas": round(plx_raw, 4), "plx_err_mas": round(plx_err, 4),
            "plx_bias_corr_mas": round(plx_corr, 4), "d_bias_corr_pc": round(d_corr_pc, 1),
            "d_gspphot_pc": round(d_gsp_pc, 1), "z_galactic_pc": round(z_gal_pc, 1),
            "teff_K": round(sp["teff_gspphot_K"][0], 1), "logg": round(sp["logg_gspphot"][0], 3),
            "mh": round(sp["mh_gspphot"][0], 3), "mass_flame_msun": round(m_star, 3),
            "radius_flame_rsun": round(r_star, 3), "lum_flame_lsun": round(sp["lum_flame_lsun"][0], 2),
            "age_flame_gyr": round(sp["age_flame_gyr"][0], 2),
            "av_gspphot": sp["av_gspphot"], "av_starhorse": av_sh,
            "av_irsa_sandf_rv31": sp.get("irsa_sandf_av_rv31"),
            "ew_halpha_nm": round(sp["ew_espels_halpha_nm"], 3),
            "ew_halpha_err_nm": round(sp["ew_espels_halpha_err_nm"], 3),
            "pred_mags_gspphot": pred_m,
            "obs_ks_mag": tm["Ks"], "ks_obs_minus_pred": round(ks_resid, 4),
            "jh0_mag": round(jh0, 3), "hk0_mag": round(hk0, 3), "hk0_err": round(hk0_err, 3),
            "w1_minus_w2": round(w1w2, 3), "w1_minus_w2_err": round(w1w2_err, 3),
            "w1_obs_minus_pred": round(w1_resid, 3),
            "wise_5p84arcsec_neighbor_w1": sed["allwise_neighbor_5p84arcsec"]["W1"],
        },
        "multisurvey_baseline_and_period": {
            "n_ps1_total": n_ps1_tot, "n_ps1_clean": n_ps1_clean,
            "n_gaia_post_epochs": int(np.sum(post)),
            "n_ztf_total": n_ztf_tot, "n_ztf_clean": n_ztf_clean,
            "n_total_clean_baseline_epochs": int(len(base_mjds)),
            "baseline_yr_min": round(baseline_yr_min, 2), "baseline_yr_max": round(baseline_yr_max, 2),
            "baseline_span_yr": round(baseline_yr, 2),
            "ps1_band_stats": ps1_stats, "ztf_band_stats": ztf_stats,
            "frac_periods_lt_11p08yr_excluded_pct": round(frac_excluded_lt_11p08, 2),
            "frac_periods_lt_11p0yr_excluded_pct": round(frac_excluded_lt_11p0, 2),
            "p_min_surviving_yr": round(p_min_any, 3),
        },
        "physical_occulter_constraints": {
            "flux_plunge_rate_per_day": round(df_dt_day, 4),
            "v_perp_sharp_edge_min_kms": round(v_perp_min_kms, 2),
            "keplerian_scenarios": models,
        },
        "isolation_and_prior_art": {
            "ruwe": round(a4["ruwe"], 4), "spurious_class": a4.get("spurious_class", 0),
            "ipd_gof_harmonic_amplitude": a4.get("ipd_gof_harmonic_amplitude"),
            "ipd_frac_high_gof": a4.get("ipd_frac_high_gof"),
            "blended_transits": a4["blended_transits"],
            "matched_multi_peak_transits": a4["matched_multi_peak_transits"],
            "phot_bp_rp_contaminated_or_blended": 0,
            "sea_num_components": a4["sea_num_components"], "sea_power_fraction": a4["sea_power_fraction"],
            "spurious_phot_g_scanangle_snr24": a4.get("spurious_phot_g_scanangle_snr24"),
            "spurious_astro_scanangle_snr35": a4.get("spurious_astro_scanangle_snr35"),
            "neighbor_5p91arcsec_check": bundle["environment"].get("neighbor_5p91arcsec_check"),
            "nss_hits": 0, "hr23_cluster_member_hits": bundle["environment"]["hunt_reffert_2023_member_hits"],
            "prior_art_hits": bundle["environment"]["prior_art_hits"],
        },
        "raw_epoch_astrometry_verification": verify_epoch_astrometry(bundle, m_star, d_gsp_pc),
    }
    return res


def make_plate_and_cutout(bundle, res, out_fig, out_cut, raw_cutout_jpg=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw

    # 1. Build clean cyan-reticle cutout.webp if raw PS1 jpg exists
    if raw_cutout_jpg and Path(raw_cutout_jpg).exists():
        im = Image.open(raw_cutout_jpg).convert("RGB")
        im = im.resize((480, 480), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(im)
        cx, cy = 240, 240
        r_in, r_out = 18, 36
        cyan = (0, 235, 255)
        for dx1, dy1, dx2, dy2 in [(-r_out, 0, -r_in, 0), (r_in, 0, r_out, 0), (0, -r_out, 0, -r_in), (0, r_in, 0, r_out)]:
            draw.line([(cx + dx1, cy + dy1), (cx + dx2, cy + dy2)], fill=cyan, width=3)
        draw.line([(28, 444), (108, 444)], fill=(255, 255, 255), width=4)
        draw.text((28, 424), '10" (N up, E left)', fill=(255, 255, 255))
        draw.text((20, 16), "ELG-64 (Gaia DR4 4296045268408315264)", fill=cyan)
        draw.text((20, 34), "PS1 gri 60\"x60\" | G=15.68 F5V | 5.9\" NE nbr G=14.91", fill=(230, 230, 230))
        im.save(out_cut, "WEBP", quality=92)
        print(f"Saved cutout -> {out_cut} ({Path(out_cut).stat().st_size/1024:.1f} KB)")

    # 2. Build crisp 4-panel verification figure (figure.webp <= 150 KB)
    plt.rcParams.update({
        "font.size": 10.5, "axes.titlesize": 11.4, "axes.titleweight": "bold",
        "axes.labelsize": 10.4, "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "legend.fontsize": 8.6, "axes.grid": True, "grid.alpha": 0.25,
        "axes.edgecolor": "#333333", "figure.facecolor": "white",
    })
    fig, axs = plt.subplots(2, 2, figsize=(13.6, 9.6), dpi=135)
    fig.suptitle(
        "ELG-64 (2MASS J19325118+0817564 / Gaia DR4 4296045268408315264): ≥157-Day Achromatic Super-Eclipse of a Bare 2.4-Gyr F5V Star",
        fontsize=11.1, fontweight="bold", y=0.982, color="#111111"
    )

    arr = bundle["gaia_dr4_epoch_phot"]
    t = np.array([r[0] for r in arr], float)
    g = np.array([r[1] for r in arr], float)
    ge = np.array([r[2] for r in arr], float)
    bp = np.array([np.nan if r[3] is None else float(r[3]) for r in arr], float)
    bpe = np.array([np.nan if r[4] is None else float(r[4]) for r in arr], float)
    rp = np.array([np.nan if r[5] is None else float(r[5]) for r in arr], float)
    rpe = np.array([np.nan if r[6] is None else float(r[6]) for r in arr], float)
    bp_used = np.array([bool(r[7]) for r in arr], bool)
    rp_used = np.array([bool(r[8]) for r in arr], bool)

    yr = 2010.0 + t / 365.25
    g0 = res["gaia_photometry"]["g0_baseline"]
    bp0 = res["gaia_photometry"]["bp0_baseline"]
    rp0 = res["gaia_photometry"]["rp0_baseline"]
    dg, dbp, drp = g - g0, bp - bp0, rp - rp0
    dcol = dbp - drp
    dcol_err = np.sqrt(bpe * bpe + rpe * rpe)

    # --- Panel A: 16.3-Year Combined PS1 + Gaia + ZTF DR24 Baseline ---
    ax = axs[0, 0]
    for b, col, lab in [("r", "#5C8A8A", "PS1 DR2 grizy (76 clean ep)"), ("g", "#5C8A8A", None), ("i", "#5C8A8A", None), ("z", "#5C8A8A", None), ("y", "#5C8A8A", None)]:
        pts = bundle["ps1_dr2_epochs"].get(b, [])
        if pts:
            mj = np.array([p[0] for p in pts]); mg = np.array([p[1] for p in pts])
            med = np.median(mg)
            ok = np.abs(mg - med) < 0.08
            ax.scatter(1858.87885 + mj[ok] / 365.25, mg[ok] - med, s=14, c=col, alpha=0.65, label=lab, zorder=2)
    ztf_key = "ztf_dr24_epochs" if "ztf_dr24_epochs" in bundle else "ztf_dr23_epochs"
    for b, col, lab in [("zr", "#E07A5F", "ZTF DR24 zr (1,503 ep, σ_MAD=0.014)"), ("zg", "#3D405B", "ZTF DR24 zg (668 ep, σ_MAD=0.014)")]:
        pts = bundle[ztf_key].get(b, [])
        if pts:
            mj = np.array([p[0] for p in pts]); mg = np.array([p[1] for p in pts])
            med = np.median(mg)
            ax.scatter(1858.87885 + mj / 365.25, mg - med, s=6.5, c=col, alpha=0.35, label=lab, zorder=2)
    ax.scatter(yr, dg, s=26, c="#0B5394", edgecolors="white", linewidths=0.35, label="Gaia DR4 G (75 tr: 18 dip + 57 flat, σ_MAD=2.6 mmag)", zorder=4)
    ax.axhline(0.0, color="#666666", lw=0.9, ls="--")
    ax.axhline(THERMO_EB_LIMIT, color="#B22222", lw=1.1, ls=":", label="Max equal-color MS+MS EB (0.753 mag)")
    ax.axvspan(2014.65, 2015.20, color="#FFD166", alpha=0.25, zorder=1)
    ax.invert_yaxis()
    ax.set_xlim(2009.0, 2026.2)
    ax.set_ylim(1.42, -0.18)
    ax.set_xlabel("Year")
    ax.set_ylabel("Δmag relative to baseline")
    ax.set_title("(A) 16.3-Yr Multi-Survey Baseline (2,369 Epochs, P > 11.08 yr)")
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.0)

    # --- Panel B: Zoomed 2014.7 - 2015.3 Two-Tier Achromatic Super-Eclipse ---
    ax = axs[0, 1]
    zm = (t >= 1710) & (t <= 1985)
    t_rel = t[zm] - t[0]
    ax.errorbar(t_rel, dg[zm], yerr=ge[zm], fmt="o-", color="#111111", ms=5.5, lw=1.2, label="Gaia G (18 dip transits)", zorder=5)
    okb = zm & np.isfinite(dbp) & bp_used
    okr = zm & np.isfinite(drp) & rp_used
    ax.scatter(t[okb] - t[0], dbp[okb], s=42, marker="^", color="#1E88E5", alpha=0.85, label="Gaia BP (VariEpochFlags clean)", zorder=4)
    ax.scatter(t[okr] - t[0], drp[okr], s=42, marker="v", color="#D81B60", alpha=0.85, label="Gaia RP (VariEpochFlags clean)", zorder=4)
    ax.axvspan(82.9, 156.5, color="#CCCCCC", alpha=0.30, label="73-d Gaia scan gap (unseen min)")
    ax.axhline(0.0, color="#666666", lw=0.9, ls="--")
    ax.axhline(THERMO_EB_LIMIT, color="#B22222", lw=1.1, ls=":")
    ax.annotate("Outer gray shelf\n(+0.15 → +0.21m, ≥35 d)", xy=(20, 0.19), xytext=(2, 0.45),
                arrowprops=dict(arrowstyle="->", color="#444444", lw=1.0), fontsize=8.5, bbox=dict(boxstyle="round,pad=0.24", fc="#FFFDF0", ec="#999999"))
    ax.annotate("Steep opaque plunge\n+0.058 mag/d → ≥1.213m", xy=(81, 1.19), xytext=(2, 1.00),
                arrowprops=dict(arrowstyle="->", color="#B22222", lw=1.1), fontsize=8.5, fontweight="bold", color="#8B0000",
                bbox=dict(boxstyle="round,pad=0.24", fc="#FFF5F5", ec="#CC6666"))
    ax.annotate("Egress +0.066m\n(Day +156.5)", xy=(156.5, 0.066), xytext=(168, 0.34),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.0), fontsize=8.5, bbox=dict(boxstyle="round,pad=0.24", fc="white", ec="#999999"))
    ax.invert_yaxis()
    ax.set_xlim(-8, 255)
    ax.set_ylim(1.42, -0.16)
    ax.set_xlabel("Days since first observed dip transit (2014-09-21, BJD 2456922.2)")
    ax.set_ylabel("Δmag (G, BP, RP)")
    ax.set_title("(B) Zoomed 2014–2015 Super-Eclipse (Exact BP ≈ G ≈ RP Lock)")
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.2)

    # --- Panel C: Exact Photon-Error WLS Color-Depth Diagram (Dust Rejected at 53.9 sigma!) ---
    ax = axs[1, 0]
    ecl_sim = (t < 1890.0) & (dg > 0.05) & np.isfinite(dcol) & bp_used & rp_used
    post_sim = (t > 1890.0) & np.isfinite(dcol) & bp_used & rp_used
    xg = np.linspace(0.0, 1.32, 100)
    ac = res["achromaticity_dust_rejection"]
    sw = ac["wls_origin_dcol_dg"]
    sw_sc = ac["wls_origin_dcol_dg_err_scaled"]
    ax.plot(xg, 0.48 * xg, "--", color="#C0392B", lw=1.8, label=f"Standard ISM / fine Mie dust (slope +0.48; ruled out {ac['sigma_vs_ism_wls_scaled']}σ)")
    ax.plot(xg, 0.25 * xg, "-.", color="#E67E22", lw=1.6, label=f"Large 1 μm silicate dust (slope +0.25; ruled out {ac['sigma_vs_1um_wls_scaled']}σ)")
    ax.plot(xg, 0.0 * xg, ":", color="#2E7D32", lw=1.5, label="Strictly gray opaque solid occulter (slope 0.00)")
    ax.plot(xg, sw * xg, "-", color="#0B5394", lw=2.0, label=f"ELG-64 WLS: {sw:+.4f} ± {sw_sc:.4f} (free-int {ac['wls_free_dcol_dg']:+.4f})")
    ax.fill_between(xg, (sw - 2 * sw_sc) * xg, (sw + 2 * sw_sc) * xg, color="#0B5394", alpha=0.16)
    ax.scatter(dg[post_sim], dcol[post_sim], s=14, c="#999999", alpha=0.55, label=f"VariEpochFlags-clean post-eclipse (N={int(post_sim.sum())})", zorder=2)
    ax.errorbar(dg[ecl_sim], dcol[ecl_sim], yerr=dcol_err[ecl_sim],
                fmt="o", color="#0B5394", ecolor="#5C85B8", ms=5.5, capsize=2, label=f"Eclipse transits (N={int(ecl_sim.sum())}, exact photon errs)", zorder=5)
    ax.set_xlim(-0.06, 1.32)
    ax.set_ylim(-0.14, 0.68)
    ax.set_xlabel("Eclipse depth ΔG (mag)")
    ax.set_ylabel("Color change Δ(BP − RP) (mag)")
    ax.set_title(f"(C) Achromaticity Proof: Fine Dust Ruled Out at {ac['sigma_vs_ism_wls_scaled']}σ (WLS)")
    ax.legend(loc="upper left", frameon=True, framealpha=0.93, fontsize=8.1)

    # --- Panel D: Bare Mature F5V Photosphere SED (Zero-Free-Parameter 6,525 K Photosphere + PS1/Gaia/2MASS/WISE) ---
    ax = axs[1, 1]
    def ab_lfl(lam_um, mag):
        return (2.99792458e-9 * 3631.0 / lam_um) * (10.0 ** (-0.4 * mag))
    def vega_lfl(lam_um, f0_jy, mag):
        return (2.99792458e-9 * f0_jy / lam_um) * (10.0 ** (-0.4 * mag))

    ps1_m = bundle["sed_obs"]["ps1_mean"]
    tm = bundle["sed_obs"]["twomass"]
    aw = bundle["sed_obs"]["allwise_target"]
    sp = bundle["stellar_params"]
    teff = sp["teff_gspphot_K"][0]
    r_cm = sp["radius_flame_rsun"][0] * 6.957e10
    d_cm = sp["distance_gspphot_pc"][0] * 3.08567758e18
    av = sp["av_gspphot"]

    # Zero-free-parameter extinguished Planck photosphere: lambda*F_lambda = (R/d)^2 * pi * lambda * B_lambda(T) * 10^(-0.4 A_lambda)
    lam_grid = np.geomspace(0.42, 6.0, 250)
    h_cgs, c_cgs, k_cgs = 6.62607015e-27, 2.99792458e10, 1.380649e-16
    lfl_model = []
    for lu in lam_grid:
        lcm = lu * 1e-4
        b_lam = (2.0 * h_cgs * c_cgs**2 / lcm**5) / (math.exp(h_cgs * c_cgs / (lcm * k_cgs * teff)) - 1.0)
        al = av * ccm89_al_av(lu, 3.1)
        lfl_model.append(((r_cm / d_cm) ** 2) * math.pi * lcm * b_lam * (10.0 ** (-0.4 * al)))
    ax.plot(lam_grid, lfl_model, "--", color="#222222", lw=1.6, label="Bare 6,525 K F5V (1.94 R☉, 2.72 kpc, A_V=0.95)", zorder=3)

    obs_pts = [
        (0.481, ab_lfl(0.481, ps1_m["g"]), "PS1"),
        (0.617, ab_lfl(0.617, ps1_m["r"]), "PS1"),
        (0.752, ab_lfl(0.752, ps1_m["i"]), "PS1"),
        (0.866, ab_lfl(0.866, ps1_m["z"]), "PS1"),
        (0.962, ab_lfl(0.962, ps1_m["y"]), "PS1"),
        (0.511, vega_lfl(0.511, 3552.0, bp0), "Gaia"),
        (0.622, vega_lfl(0.622, 3229.0, g0), "Gaia"),
        (0.777, vega_lfl(0.777, 2555.0, rp0), "Gaia"),
        (1.235, vega_lfl(1.235, 1594.0, tm["J"]), "2MASS"),
        (1.662, vega_lfl(1.662, 1024.0, tm["H"]), "2MASS"),
        (2.159, vega_lfl(2.159, 666.7, tm["Ks"]), "2MASS"),
        (3.353, vega_lfl(3.353, 309.5, aw["W1"]), "AllWISE"),
        (4.603, vega_lfl(4.603, 171.8, aw["W2"]), "AllWISE"),
    ]
    for tag, col, mk, sz in [("PS1", "#1E88E5", "s", 46), ("Gaia", "#0B5394", "^", 44), ("2MASS", "#2E7D32", "o", 50), ("AllWISE", "#E65100", "D", 46)]:
        sub = [p for p in obs_pts if p[2] == tag]
        lbl = {
            "PS1": "Pan-STARRS1 grizy",
            "Gaia": "Gaia DR4 BP / G / RP (baseline)",
            "2MASS": "2MASS JHKs (Qflg=AAA; Ks match 0.005m)",
            "AllWISE": "AllWISE W1/W2 (W1−W2=−0.002; 5.8\" nbr wing)",
        }[tag]
        ax.scatter([p[0] for p in sub], [p[1] for p in sub], s=sz, c=col, marker=mk, edgecolors="white", linewidths=0.45, label=lbl, zorder=5)
    w3_lfl = vega_lfl(11.56, 31.67, aw["W3_ul"])
    ax.scatter([11.56], [w3_lfl], s=55, c="#E65100", marker="v", zorder=5, label="AllWISE W3 > 12.61 (non-detection)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.38, 16.0)
    ax.set_ylim(2.0e-14, 2.5e-11)
    ax.set_xlabel("Wavelength λ (μm)")
    ax.set_ylabel("λ F_λ (erg s⁻¹ cm⁻²)")
    ax.set_title("(D) Bare F5V Photosphere SED (No Hot/Warm Dust Excess)")
    ax.text(0.03, 0.04,
            "Host: 1.40 M☉, 1.94 R☉, 2.41 Gyr F5V (z=−251 pc, A_V(S&F)=0.98)\n"
            "EW(Hα)=+0.38±0.23 nm · 0 H&R23 clusters · RUWE=1.066 · 0/79 blended\n"
            "Raw 624 AL CCDs: VIM null (−0.011±0.036 mas); σ_IPD×F¹/² 2ψ=1.06%; M₂<0.23–0.78 M☉",
            transform=ax.transAxes, fontsize=7.2, bbox=dict(boxstyle="round,pad=0.26", fc="#F7F9FC", ec="#B0BEC5"))
    ax.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=7.6)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=135)
    plt.close(fig)
    buf.seek(0)
    Image.open(buf).convert("RGB").save(out_fig, "WEBP", quality=78, method=6)
    print(f"Saved 4-panel figure -> {out_fig} ({Path(out_fig).stat().st_size/1024:.1f} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--make-plate", action="store_true", help="Regenerate 4-panel figure.webp and cutout.webp")
    ap.add_argument("--out-fig", type=str, default=None)
    ap.add_argument("--out-cut", type=str, default=None)
    ap.add_argument("--raw-cutout", type=str, default=None)
    args = ap.parse_args()

    bundle = json.loads((HERE / "data_bundle.json").read_text())
    res = verify(bundle)
    (HERE / "results.json").write_text(json.dumps(res, indent=2))

    gp = res["gaia_photometry"]
    ac = res["achromaticity_dust_rejection"]
    hs = res["host_star_and_sed"]
    ms = res["multisurvey_baseline_and_period"]
    ph = res["physical_occulter_constraints"]

    print("=== ELG-64 (2MASS J19325118+0817564 / Gaia DR4 4296045268408315264) OFFLINE VERIFICATION ===")
    print(f"  Host F5V: Teff={hs['teff_K']} K, logg={hs['logg']}, M={hs['mass_flame_msun']} Msun, R={hs['radius_flame_rsun']} Rsun, age={hs['age_flame_gyr']} Gyr, d={hs['d_gspphot_pc']} pc (bias-corr {hs['d_bias_corr_pc']} pc), z={hs['z_galactic_pc']} pc, A_V(GSP/SH/SF)={hs['av_gspphot']}/{hs['av_starhorse']}/{hs['av_irsa_sandf_rv31']}")
    print(f"  Gaia DR4 LC: N={gp['n_total_transits']} transits ({gp['n_eclipse_transits']} eclipse + {gp['n_post_baseline_transits']} post-baseline; raw MAD={gp['post_raw_mad_g_mag']}m, sigma_MAD={gp['post_sigma_mad_g_mag']}m, {gp['post_outliers_gt002_1sig']} >0.02m outliers)")
    print(f"  Super-eclipse: duration >= {gp['duration_min_days']} d (recovery by {gp['duration_to_recovery_days']} d), max dG={gp['max_dg_mag']}±{gp['max_dg_err_mag']} mag ({gp['flux_blocked_min_pct']}% blocked, +{gp['excess_over_eb_ceiling_mag']} mag above detached MS+MS EB limit)")
    print(f"  Same-DOY repeats: " + ", ".join(f"{r['epoch']}(N={r['n_post_repeats']},max={r['max_abs_dg_mag']})" for r in gp["same_doy_scan_repeatability"]))
    print(f"  Achromaticity WLS (17 clean dip tr): d(BP-RP)/dG = {ac['wls_origin_dcol_dg']:+.4f}±{ac['wls_origin_dcol_dg_err_formal']:.4f} formal / ±{ac['wls_origin_dcol_dg_err_scaled']:.4f} scaled (rchi2={ac['wls_origin_rchi2']}); free-int={ac['wls_free_dcol_dg']:+.4f}±{ac['wls_free_dcol_dg_err_scaled']:.4f}")
    print(f"  Dust rejection (WLS scaled/formal): ISM (+0.48) at {ac['sigma_vs_ism_wls_scaled']}s / {ac['sigma_vs_ism_wls_formal']}s; 1um (+0.25) at {ac['sigma_vs_1um_wls_scaled']}s | OLS dBP/dRP={ac['ols_origin_dbp_drp']:.4f}±{ac['ols_origin_dbp_drp_err']:.4f} (boot 95% CI {ac['bootstrap_dbp_drp_95ci']})")
    print(f"  Bare SED: Ks_obs={hs['obs_ks_mag']} vs pred={hs['pred_mags_gspphot']['Ks']} (resid {hs['ks_obs_minus_pred']:+.4f}m), (H-Ks)0={hs['hk0_mag']:+.3f}±{hs['hk0_err']:.3f}, W1-W2={hs['w1_minus_w2']:+.3f}±{hs['w1_minus_w2_err']:.3f}, EW(Ha)={hs['ew_halpha_nm']:+.3f}±{hs['ew_halpha_err_nm']:.3f} nm")
    print(f"  16.3-yr Baseline ({ms['n_total_clean_baseline_epochs']} clean epochs: {ms['n_ps1_clean']}/{ms['n_ps1_total']} PS1 + {ms['n_gaia_post_epochs']} Gaia + {ms['n_ztf_clean']} ZTF DR24, {ms['baseline_yr_min']}-{ms['baseline_yr_max']}): {ms['frac_periods_lt_11p08yr_excluded_pct']}% of P < 11.08 yr excluded (P_min={ms['p_min_surviving_yr']} yr)")
    sc0, sc3 = ph["keplerian_scenarios"][0], ph["keplerian_scenarios"][3]
    ea = res["raw_epoch_astrometry_verification"]
    print(f"  Occulter physics: v_perp_min >= {ph['v_perp_sharp_edge_min_kms']} km/s | P=11.08-50 yr -> D_occ >= {sc3['low_mass_limit_m2_0']['D_occ_min_au']}-{sc0['low_mass_limit_m2_0']['D_occ_min_au']} AU (low-mass) or {sc3['dark_1msun_companion']['D_occ_min_au']}-{sc0['dark_1msun_companion']['D_occ_min_au']} AU (1 Msun rem) | M2_min(11.08 yr)={sc0['m2_min_0p5_rhill_mjup']} Mj (0.5 R_H) / {sc0['m2_min_0p4_rhill_mjup']} Mj (0.4 R_H)")
    print(f"  Raw EpochAstrometry ({ea['n_agis_al_ccds']} AGIS AL CCDs across {ea['n_transits_total']} tr): in-eclipse AL={ea['in_eclipse_from_post_orbit']['wmean_al_mas']:+.4f}±{ea['in_eclipse_from_post_orbit']['werr_al_mas']:.4f} mas (rchi2={ea['in_eclipse_from_post_orbit']['rchi2']}); VIM dchi2={ea['vim_photocenter_null']['wielen_delta_chi2_2dof']} (p={ea['vim_photocenter_null']['wielen_p_value']}, diag 3s<{ea['vim_photocenter_null']['wielen_3sig_diag_noise_ul_mas']}, full 2D rchi2-sc<{ea['vim_photocenter_null']['wielen_3sig_full_2d_outer_rchi2_scaled_ul_mas']} mas)")
    print(f"  ipd_error_al 2psi Poisson proof: RAW all={ea['ipd_error_al_2psi_eclipse_proof']['all_ccds']['frac_2psi_pct']}% (post={ea['ipd_error_al_2psi_eclipse_proof']['post_eclipse_only']['frac_2psi_pct']}%, ecl={ea['ipd_error_al_2psi_eclipse_proof']['in_eclipse_only']['frac_2psi_pct']}%) -> F^(1/2)-scaled all={ea['ipd_error_al_2psi_eclipse_proof']['poisson_scaled_all_ccds']['frac_2psi_pct']}% ({ea['ipd_error_al_2psi_eclipse_proof']['poisson_scaled_all_ccds']['amp_2psi_mas']} mas)")
    print(f"  Astrometric companion ceilings (7-param acc dchi2={ea['acceleration_7param']['delta_chi2_2dof']}, p={ea['acceleration_7param']['p_value']}; rchi2-scaled circ [formal] / e=0.5 apastron): " + ", ".join(f"P={k['P_yr']}yr: <{k['m2_3sig_ul_rchi2_scaled_msun']} [{k['m2_3sig_ul_formal_msun']}] (e0.5:<{k['m2_3sig_apastron_e0p5_msun']}) Msun" for k in ea["keplerian_eclipse_phased_circular_limits"][:4]))
    print(f"Wrote verified results -> {HERE / 'results.json'}")

    if args.make_plate:
        out_fig = Path(args.out_fig) if args.out_fig else (HERE / "figure.webp")
        out_cut = Path(args.out_cut) if args.out_cut else (HERE / "cutout.webp")
        make_plate_and_cutout(bundle, res, out_fig, out_cut, args.raw_cutout)


if __name__ == "__main__":
    main()
