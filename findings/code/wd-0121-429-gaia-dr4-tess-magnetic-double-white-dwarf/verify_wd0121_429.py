#!/usr/bin/env python3
"""
Standalone, offline pure-NumPy verifier (v2.0, post-hostile-audit) for:
  WD 0121-429 (LHS 1243 / LP 991-16 / Gaia DR4 4983839647522981504 / TIC 262548040)
  18.41-pc rapidly spinning (12.737-min) magnetic white dwarf resolved as a
  12.615-day double white dwarf via raw Gaia DR4 CCD astrometry, 12.01-year
  Gaia DR4 + TESS spin-clock phase coherence, and 8-year TESS pulsar-style
  Romer light-travel-time (O-C) timing.

Dependencies: Python 3 stdlib + NumPy ONLY. No network access required.
Usage:
  python3 -I verify_wd0121_429.py
"""
import json
import math
import os
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE_PATH = os.path.join(HERE, "wd0121_429_bundle.json")
OUT_PATH = os.path.join(HERE, "results.json")

# Physical constants (exact SI / IAU)
G_SI = 6.67430e-11
M_SUN = 1.98847e30
AU_M = 1.495978707e11
C_SI = 2.99792458e8
DAY_S = 86400.0
T_REF_J2017P5_D = 2739.375  # J2017.5 - J2010.0 = BJD 2457936.875 = BTJD 936.875
GAIA_TO_BTJD = -1802.5      # 2455197.5 - 2457000.0
L_B = 1.550519768e-8        # IAU 2006 TCB - TDB rate
JD_1977 = 2443144.5003725
MONTREAL_0P6_DA_MG = 13.997  # Montreal May 2026 Table_Mass_0.60 pure-H DA at BP-RP = 0.73185


def gaia_tcb_to_btjd_tdb(t_gaia_d):
    jd_tcb = t_gaia_d + 2455197.5
    # Exact IAU 2006 linear relation: TCB - TDB = L_B * (JD - JD_1977)*86400 + 6.55e-5 s
    tcb_minus_tdb_s = L_B * (jd_tcb - JD_1977) * DAY_S + 6.55e-5
    return (jd_tcb - tcb_minus_tdb_s / DAY_S) - 2457000.0


def log_p_to_z_2sided(log_p):
    """Exact two-sided Gaussian equivalent Z-score from ln(p) (stdlib only, zero underflow)."""
    if log_p >= 0.0:
        return 0.0
    if log_p > -680.0:
        p = math.exp(log_p)
        lo, hi = 0.0, 38.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if math.erfc(mid / math.sqrt(2.0)) > p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    # Asymptotic inversion for extreme tails p < 1e-295:
    # ln(erfc(z/sqrt(2))) ~ -z^2/2 - 0.5*ln(pi/2) - ln(z) + ln(1 - 1/z^2 + 3/z^4)
    z = math.sqrt(-2.0 * log_p)
    c_pi = 0.5 * math.log(0.5 * math.pi)
    for _ in range(8):
        f = -0.5 * z * z - c_pi - math.log(z) + math.log(1.0 - 1.0 / (z * z) + 3.0 / (z**4)) - log_p
        fp = -z - 1.0 / z
        z -= f / fp
    return z


def chi2_sf_p_z(x, dof):
    """Exact survival p-value and equivalent two-sided Gaussian Z-score for chi2(dof in {1,2,4})."""
    if x <= 0.0:
        return 1.0, 0.0
    if dof == 1:
        z = math.sqrt(x)
        p = math.erfc(z / math.sqrt(2.0))
        return p, z
    if dof == 2:
        log_p = -0.5 * x
    elif dof == 4:
        log_p = math.log(1.0 + 0.5 * x) - 0.5 * x
    else:
        raise ValueError(f"Unsupported dof={dof}")
    p = math.exp(log_p) if log_p > -700.0 else 0.0
    return p, log_p_to_z_2sided(log_p)


def f_test_p_z(f_stat, d1, d2):
    """Exact closed-form F(d1, d2) survival p-value and two-sided Z-score for even d1 in {2, 4}."""
    if f_stat <= 0.0:
        return 1.0, 0.0
    x = d2 / (d2 + d1 * f_stat)
    a = 0.5 * d2
    if d1 == 2:
        log_p = a * math.log(x)
    elif d1 == 4:
        log_p = a * math.log(x) + math.log(1.0 + a * (1.0 - x))
    else:
        raise ValueError(f"Unsupported d1={d1}")
    p = math.exp(log_p) if log_p > -700.0 else 0.0
    return p, log_p_to_z_2sided(log_p)


def fit_wls(X, y, e):
    W = 1.0 / (e * e)
    XtW = X.T * W
    cov = np.linalg.inv(XtW @ X)
    b = cov @ (XtW @ y)
    res = y - X @ b
    chi2 = float(np.sum((res / e) ** 2))
    return b, cov, res, chi2


def thiele_innes_to_campbell(A, B, F, G):
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    disc = math.sqrt(max(0.0, u * u - v * v))
    a0 = math.sqrt(max(0.0, u + disc))
    b0 = math.sqrt(max(0.0, u - disc))
    cosi = (b0 / a0) * (1.0 if v >= 0 else -1.0) if a0 > 0 else 1.0
    inc_deg = math.degrees(math.acos(max(-1.0, min(1.0, cosi))))
    phi_node = 0.5 * math.atan2(2.0 * (A * F + B * G), (A * A + B * B) - (F * F + G * G))
    return a0, inc_deg, phi_node % math.pi


def solve_kepler(M, ecc):
    E = M.copy()
    for _ in range(7):
        E = E - (E - ecc * np.sin(E) - M) / (1.0 - ecc * np.cos(E))
    return E


def main():
    t_start = time.time()
    with open(BUNDLE_PATH, "r") as fp:
        bundle = json.load(fp)

    meta = bundle["meta"]
    nss_cat = meta["gaia_dr4_nss_orbital"]
    P_GAIA = float(nss_cat["period_d"])
    P_GAIA_ERR = float(nss_cat["period_error_d"])
    E_GAIA = float(nss_cat["eccentricity"])
    OM_GAIA_RAD = math.radians(float(nss_cat["arg_periastron_deg"]))
    TP_GAIA_BTJD = 936.875 + float(nss_cat["t_periastron_j2017p5_d"])
    PLX_DR4 = float(meta["gaia_dr4_source"]["parallax_mas"])
    D_PC = 1000.0 / PLX_DR4

    # ==========================================================================
    # SECTION 1: GAIA DR4 RAW-CCD GOLDEN ASTROMETRY (125 TRANSITS, 1,094 CCDs)
    # ==========================================================================
    tr = np.array(bundle["gaia_golden_transits"], dtype=float)
    tr_t = tr[:, 0]
    tr_psi_deg = tr[:, 1]
    tr_psi = np.radians(tr_psi_deg)
    tr_pf = tr[:, 2]
    tr_y = tr[:, 3]
    tr_e = tr[:, 4]
    tr_nccd = tr[:, 5].astype(int)
    tr_intra = tr[:, 6]
    n_tr = len(tr_t)

    tr_btjd = gaia_tcb_to_btjd_tdb(tr_t)
    dt_yr = (tr_t - T_REF_J2017P5_D) / 365.25
    sp, cp = np.sin(tr_psi), np.cos(tr_psi)

    X5 = np.column_stack([sp, cp, dt_yr * sp, dt_yr * cp, tr_pf])
    X5_35 = np.column_stack([X5, np.cos(3 * tr_psi), np.sin(3 * tr_psi),
                             np.cos(5 * tr_psi), np.sin(5 * tr_psi)])
    harm_cols = []
    for m_h in [2, 3, 4, 5, 6, 7]:
        harm_cols.extend([np.cos(m_h * tr_psi), np.sin(m_h * tr_psi)])
    X5_27 = np.column_stack([X5] + harm_cols)
    X7_acc = np.column_stack([X5, 0.5 * dt_yr**2 * sp, 0.5 * dt_yr**2 * cp])

    _, _, res5, c5_null = fit_wls(X5, tr_y, tr_e)
    _, _, _, c35_null = fit_wls(X5_35, tr_y, tr_e)
    _, _, _, c27_null = fit_wls(X5_27, tr_y, tr_e)

    def fit_gaia_circ(P_val, Xbase=X5, mask=None):
        idx = slice(None) if mask is None else mask
        phi = 2.0 * np.pi * (tr_btjd[idx] - 936.875) / P_val
        cp_i, sp_i = cp[idx], sp[idx]
        Xo = np.column_stack([Xbase[idx], cp_i * np.cos(phi), sp_i * np.cos(phi),
                              cp_i * np.sin(phi), sp_i * np.sin(phi)])
        b, cov, res, c2 = fit_wls(Xo, tr_y[idx], tr_e[idx])
        A, B, F, G = [float(x) for x in b[-4:]]
        a0, inc_deg, phi_node = thiele_innes_to_campbell(A, B, F, G)
        return c2, a0, inc_deg, phi_node, (A, B, F, G), b, cov, res

    c5_cat, a0_cat, inc_cat, pnode_cat, ti_cat, b5_cat, _, _ = fit_gaia_circ(P_GAIA, X5)
    c35_cat, a0_35, inc_35, pnode_35, _, _, _, _ = fit_gaia_circ(P_GAIA, X5_35)
    c27_cat, a0_27, inc_27, pnode_27, _, _, _, _ = fit_gaia_circ(P_GAIA, X5_27)

    p5_cat, z5_cat = chi2_sf_p_z(c5_null - c5_cat, 4)
    p35_cat, z35_cat = chi2_sf_p_z(c35_null - c35_cat, 4)
    p27_cat, z27_cat = chi2_sf_p_z(c27_null - c27_cat, 4)

    P_fine = np.linspace(12.590, 12.640, 251)
    c5_best, P_best_5p = min((fit_gaia_circ(p, X5)[0], float(p)) for p in P_fine)
    c35_best, P_best_35 = min((fit_gaia_circ(p, X5_35)[0], float(p)) for p in P_fine)
    _, a0_best, inc_best, pnode_best, _, _, _, _ = fit_gaia_circ(P_best_5p, X5)

    c7_acc, _, _, _, _, b7_acc, cov7_acc, _ = fit_gaia_circ(P_best_5p, X7_acc)
    a_ra = float(b7_acc[5]); a_ra_e = math.sqrt(float(cov7_acc[5, 5]))
    a_dec = float(b7_acc[6]); a_dec_e = math.sqrt(float(cov7_acc[6, 6]))

    def fit_gaia_ellip(P_val, ecc, Tp_btjd, Xbase=X5):
        M = 2.0 * np.pi * (tr_btjd - Tp_btjd) / P_val
        E = solve_kepler(M, ecc)
        Xo_c = np.cos(E) - ecc
        Yo_c = math.sqrt(1.0 - ecc * ecc) * np.sin(E)
        Xo = np.column_stack([Xbase, cp * Xo_c, sp * Xo_c, cp * Yo_c, sp * Yo_c])
        b, _, _, c2 = fit_wls(Xo, tr_y, tr_e)
        return c2, b[-4:]

    best_el = (1e9, P_best_5p, 0.0, 939.29)
    for e_try in np.linspace(0.02, 0.36, 18):
        for tp_try in np.linspace(936.875, 936.875 + P_best_5p, 25, endpoint=False):
            ce, _ = fit_gaia_ellip(P_best_5p, float(e_try), float(tp_try), X5)
            if ce < best_el[0]:
                best_el = (ce, P_best_5p, float(e_try), float(tp_try))
    ce, pe, ee, tpe = best_el
    for step_p, step_e, step_tp in [(0.001, 0.02, 0.25), (0.0002, 0.005, 0.06), (0.00005, 0.001, 0.015)]:
        improved = True
        while improved:
            improved = False
            for dp, de, dtp in [
                (step_p, 0, 0), (-step_p, 0, 0),
                (0, step_e, 0), (0, -step_e, 0),
                (0, 0, step_tp), (0, 0, -step_tp),
            ]:
                e_new = max(0.0, min(0.65, ee + de))
                c_try, _ = fit_gaia_ellip(pe + dp, e_new, tpe + dtp, X5)
                if c_try < ce - 1e-6:
                    ce, pe, ee, tpe = c_try, pe + dp, e_new, tpe + dtp
                    improved = True
    # Extract argument of periastron for raw-CCD best elliptical orbit (for exact eccentric Romer test)
    _, ti_el = fit_gaia_ellip(pe, ee, tpe, X5)
    Ae, Be, Fe, Ge = [float(x) for x in ti_el]
    om_plus_Om = math.atan2(Be - Fe, Ae + Ge)
    om_minus_Om = math.atan2(-Be - Fe, Ae - Ge)
    om_el_rad = 0.5 * (om_plus_Om + om_minus_Om)

    # Blind 15,000-frequency astrometric periodogram (2.5 to 1,000 d)
    f_blind = np.linspace(1.0 / 1000.0, 1.0 / 2.5, 15000)
    def blind_periodogram(Xbase):
        W_tr = 1.0 / (tr_e * tr_e)
        sw = np.sqrt(W_tr)
        Q, _ = np.linalg.qr(Xbase * sw[:, None])
        y_w = tr_y * sw
        y_perp = y_w - Q @ (Q.T @ y_w)
        dcs = np.zeros(len(f_blind))
        dt_b = tr_btjd - 936.875
        cp_w = cp * sw; sp_w = sp * sw
        for i0 in range(0, len(f_blind), 500):
            fc = f_blind[i0:i0 + 500]
            ph = 2.0 * np.pi * dt_b[:, None] * fc[None, :]
            co = np.cos(ph); si = np.sin(ph)
            for j in range(len(fc)):
                Z = np.column_stack([cp_w * co[:, j], sp_w * co[:, j],
                                     cp_w * si[:, j], sp_w * si[:, j]])
                Zp = Z - Q @ (Q.T @ Z)
                rhs = Zp.T @ y_perp
                try:
                    dcs[i0 + j] = float(np.linalg.solve(Zp.T @ Zp, rhs) @ rhs)
                except np.linalg.LinAlgError:
                    dcs[i0 + j] = 0.0
        i_top = int(np.argmax(dcs))
        f_top = float(f_blind[i_top])
        m_other = np.abs(f_blind - f_top) > 0.002
        i_sec = int(np.where(m_other)[0][int(np.argmax(dcs[m_other]))])
        return {
            "top_period_d": round(1.0 / f_top, 5),
            "top_dchi2": round(float(dcs[i_top]), 2),
            "second_period_d": round(1.0 / float(f_blind[i_sec]), 5),
            "second_dchi2": round(float(dcs[i_sec]), 2),
        }

    blind_5p = blind_periodogram(X5)
    blind_35 = blind_periodogram(X5_35)

    # Split-half DR3 vs Post-DR3 + exact 4x4 Thiele-Innes consistency test!
    m_dr3 = tr_t < 2704.5
    m_pdr3 = ~m_dr3
    _, _, _, c5_h1_null = fit_wls(X5[m_dr3], tr_y[m_dr3], tr_e[m_dr3])
    _, _, _, c5_h2_null = fit_wls(X5[m_pdr3], tr_y[m_pdr3], tr_e[m_pdr3])
    c5_h1, a0_h1, inc_h1, _, ti_h1, _, cov_h1, _ = fit_gaia_circ(P_GAIA, X5, m_dr3)
    c5_h2, a0_h2, inc_h2, _, ti_h2, _, cov_h2, _ = fit_gaia_circ(P_GAIA, X5, m_pdr3)
    _, z_h1 = chi2_sf_p_z(c5_h1_null - c5_h1, 4)
    _, z_h2 = chi2_sf_p_z(c5_h2_null - c5_h2, 4)
    dti = np.array(ti_h1) - np.array(ti_h2)
    cov_sum_ti = cov_h1[-4:, -4:] + cov_h2[-4:, -4:]
    chi2_ti_diff = float(dti @ np.linalg.solve(cov_sum_ti, dti))
    p_ti_diff, z_ti_diff = chi2_sf_p_z(chi2_ti_diff, 4)

    # Leave-One-Transit-Out (LOTO) jackknife under 5p and 5p+3,5psi
    loto_5p, loto_35 = [], []
    for idx_drop in range(n_tr):
        mk = np.ones(n_tr, dtype=bool); mk[idx_drop] = False
        loto_5p.append(fit_wls(X5[mk], tr_y[mk], tr_e[mk])[3] - fit_gaia_circ(P_GAIA, X5, mk)[0])
        loto_35.append(fit_wls(X5_35[mk], tr_y[mk], tr_e[mk])[3] - fit_gaia_circ(P_GAIA, X5_35, mk)[0])
    _, z_loto_5p = chi2_sf_p_z(float(min(loto_5p)), 4)
    _, z_loto_35 = chi2_sf_p_z(float(min(loto_35)), 4)

    phi_cat = 2.0 * np.pi * (tr_btjd - 936.875) / P_GAIA
    A_c, B_c, F_c, G_c = ti_cat
    orb_al_pred = (A_c * cp + B_c * sp) * np.cos(phi_cat) + (F_c * cp + G_c * sp) * np.sin(phi_cat)
    obs_al_orb = tr_y - X5 @ b5_cat[:5]
    t_node_btjd = 936.875 + (pnode_cat / (2.0 * math.pi)) * P_GAIA
    t_node_bjd = 2457000.0 + t_node_btjd
    sl_hist = np.array(meta["scanning_law_control_11p8_13p4"]["bin_counts"], dtype=float)

    gaia_res = {
        "n_transits": n_tr,
        "n_ccds_agis": int(np.sum(tr_nccd)),
        "max_intra_transit_rchi2": round(float(np.max(tr_intra)), 3),
        "n_corrupt_transits_gt5": int(np.sum(tr_intra > 5.0)),
        "chi2_5p_null": round(c5_null, 2),
        "rchi2_5p_null": round(c5_null / (n_tr - 5), 3),
        "rms_5p_null_mas": round(float(np.std(res5)), 4),
        "at_P_gaia_catalog": {
            "P_d": P_GAIA,
            "chi2_5p_circ": round(c5_cat, 2),
            "rchi2_5p_circ": round(c5_cat / (n_tr - 9), 3),
            "dchi2_5p": round(c5_null - c5_cat, 2),
            "z_chi2_4dof_5p": round(z5_cat, 2),
            "a0_5p_mas": round(a0_cat, 4),
            "inc_5p_deg": round(inc_cat, 1),
            "phi_node_deg": round(math.degrees(pnode_cat), 2),
            "t_node_btjd": round(t_node_btjd, 4),
            "t_node_bjd": round(t_node_bjd, 4),
            "thiele_innes_5p": [round(x, 5) for x in ti_cat],
            "chi2_35_null": round(c35_null, 2),
            "chi2_35_circ": round(c35_cat, 2),
            "dchi2_35": round(c35_null - c35_cat, 2),
            "z_chi2_4dof_35": round(z35_cat, 2),
            "a0_35_mas": round(a0_35, 4),
            "chi2_27_null": round(c27_null, 2),
            "chi2_27_circ": round(c27_cat, 2),
            "rchi2_27_circ": round(c27_cat / (n_tr - 21), 3),
            "dchi2_27": round(c27_null - c27_cat, 2),
            "z_chi2_4dof_27": round(z27_cat, 2),
            "a0_27_mas": round(a0_27, 4),
        },
        "best_raw_ccd_fits": {
            "P_5p_circ_d": round(P_best_5p, 6),
            "chi2_5p_circ": round(c5_best, 2),
            "rchi2_5p_circ": round(c5_best / (n_tr - 9), 3),
            "a0_5p_circ_mas": round(a0_best, 4),
            "inc_5p_circ_deg": round(inc_best, 1),
            "phi_node_best_deg": round(math.degrees(pnode_best), 2),
            "P_35_circ_d": round(P_best_35, 6),
            "chi2_35_circ": round(c35_best, 2),
            "P_5p_ellip_d": round(pe, 6),
            "e_5p_ellip": round(ee, 4),
            "Tp_5p_ellip_btjd": round(tpe, 4),
            "om_5p_ellip_deg": round(math.degrees(om_el_rad) % 360.0, 2),
            "chi2_5p_ellip": round(ce, 2),
            "dchi2_ellip_over_circ": round(c5_best - ce, 2),
        },
        "acceleration_check": {
            "chi2_with_accel": round(c7_acc, 2),
            "dchi2_accel_2dof": round(c5_best - c7_acc, 2),
            "a_ra_mas_yr2": round(a_ra, 4),
            "a_ra_err_mas_yr2": round(a_ra_e, 4),
            "a_dec_mas_yr2": round(a_dec, 4),
            "a_dec_err_mas_yr2": round(a_dec_e, 4),
        },
        "blind_periodogram_2p5_1000d": {"5p": blind_5p, "5p_35psi": blind_35},
        "split_half_dr3_vs_postdr3": {
            "half1_dr3_n": int(np.sum(m_dr3)),
            "half1_dchi2": round(c5_h1_null - c5_h1, 2),
            "half1_z_chi2_4dof": round(z_h1, 2),
            "half1_rchi2": round(c5_h1 / (int(np.sum(m_dr3)) - 9), 3),
            "half1_a0_mas": round(a0_h1, 4),
            "half1_ti": [round(x, 4) for x in ti_h1],
            "half2_postdr3_n": int(np.sum(m_pdr3)),
            "half2_dchi2": round(c5_h2_null - c5_h2, 2),
            "half2_z_chi2_4dof": round(z_h2, 2),
            "half2_rchi2": round(c5_h2 / (int(np.sum(m_pdr3)) - 9), 3),
            "half2_a0_mas": round(a0_h2, 4),
            "half2_ti": [round(x, 4) for x in ti_h2],
            "ti_4dof_diff_chi2": round(chi2_ti_diff, 2),
            "ti_4dof_diff_p": round(p_ti_diff, 4),
            "ti_4dof_diff_z": round(z_ti_diff, 2),
        },
        "loto_jackknife": {
            "min_dchi2_5p": round(float(min(loto_5p)), 2),
            "min_z_chi2_4dof_5p": round(z_loto_5p, 2),
            "min_dchi2_35psi": round(float(min(loto_35)), 2),
            "min_z_chi2_4dof_35psi": round(z_loto_35, 2),
        },
        "scanning_law_11p8_13p4": {
            "total_orbits": int(meta["scanning_law_control_11p8_13p4"]["total_orbital_solutions"]),
            "bin_12p6_12p7": int(sl_hist[8]),
            "mean_per_0p1d_bin": round(float(np.mean(sl_hist)), 1),
            "std_per_0p1d_bin": round(float(np.std(sl_hist)), 1),
        },
        "spurious_signal_note": {
            "astro_scanangle_sig35_pre_orbit": round(float(meta["gaia_dr4_spurious_signal"]["astro_scanangle_sig35"]), 2),
            "astro_circ_scanangle_freq_fap_log10": round(float(meta["gaia_dr4_spurious_signal"]["astro_circ_scanangle_freq_fap"]), 2),
        },
        "al_pred_vs_obs_summary": {
            "corr_r": round(float(np.corrcoef(orb_al_pred, obs_al_orb)[0, 1]), 4),
            "slope": round(float(np.sum(orb_al_pred * obs_al_orb / tr_e**2) / np.sum(orb_al_pred**2 / tr_e**2)), 4),
        },
    }

    # ==========================================================================
    # SECTION 2: 12.01-YEAR COHERENT SPIN CLOCK (GAIA DR4 G + 9 TESS SECTORS)
    # ==========================================================================
    td = bundle["tess_clock_demod_2x"]
    F0_REF = float(td["f0_ref_d"])
    T0_G = float(td["t0_btjd_mean"])
    sec_info = td["sectors"]
    blk2 = np.array(td["blocks"], dtype=float)
    b_sec = blk2[:, 0].astype(int)
    b_t = blk2[:, 1]
    b_yC, b_yS, b_CC, b_SS, b_CS = blk2[:, 2], blk2[:, 3], blk2[:, 4], blk2[:, 5], blk2[:, 6]

    M0 = np.array([[b_CC.sum(), b_CS.sum()], [b_CS.sum(), b_SS.sum()]])
    v0 = np.array([b_yC.sum(), b_yS.sum()])
    a0_t, b0_t = np.linalg.solve(M0, v0)
    dc0_tess = float(a0_t * v0[0] + b0_t * v0[1])
    p_tess2, z_tess2 = chi2_sf_p_z(dc0_tess, 2)
    amp0_tess_ppt = math.hypot(a0_t, b0_t) * 1e3
    phi0_tess_t0g = math.atan2(b0_t, a0_t)

    blk1 = np.array(td["blocks_1x_fundamental"], dtype=float)
    M1 = np.array([[blk1[:, 4].sum(), blk1[:, 6].sum()], [blk1[:, 6].sum(), blk1[:, 5].sum()]])
    v1 = np.array([blk1[:, 2].sum(), blk1[:, 3].sum()])
    a1_t, b1_t = np.linalg.solve(M1, v1)
    dc1_tess = float(a1_t * v1[0] + b1_t * v1[1])
    p_tess1, z_tess1 = chi2_sf_p_z(dc1_tess, 2)
    phi1_tess_t0g = math.atan2(b1_t, a1_t)

    per_sector_clock = []
    epoch_times_yr = []
    epoch_phi_cyc = []
    epoch_phi_err_cyc = []
    for i_s, si in enumerate(sec_info):
        ms = (b_sec == i_s)
        Ms = np.array([[b_CC[ms].sum(), b_CS[ms].sum()], [b_CS[ms].sum(), b_SS[ms].sum()]])
        vs = np.array([b_yC[ms].sum(), b_yS[ms].sum()])
        as_, bs_ = np.linalg.solve(Ms, vs)
        dcs = float(as_ * vs[0] + bs_ * vs[1])
        cov_s = np.linalg.inv(Ms)
        amp_s = math.hypot(as_, bs_)
        phi_s = math.atan2(bs_, as_)
        # Exact phase uncertainty from 2x2 (a, b) covariance:
        g_phi = np.array([-bs_, as_]) / (amp_s * amp_s)
        sig_phi_rad = math.sqrt(max(1e-12, float(g_phi @ cov_s @ g_phi)))
        dphi_rad = ((phi_s - phi0_tess_t0g + math.pi) % (2.0 * math.pi)) - math.pi
        t_mid_s = 0.5 * (si["btjd_min"] + si["btjd_max"])
        epoch_times_yr.append((t_mid_s - T0_G) / 365.25)
        epoch_phi_cyc.append(dphi_rad / (2.0 * math.pi))
        epoch_phi_err_cyc.append(sig_phi_rad / (2.0 * math.pi))
        per_sector_clock.append({
            "sector": si["sector"],
            "expt_s": si["expt_s"],
            "n_pts": si["n_pts"],
            "btjd_mid": round(t_mid_s, 2),
            "crowdsap": si["crowdsap"],
            "rms_over_err": si["rms_over_err"],
            "dchi2_cal": round(dcs, 2),
            "amp_corr_ppt": round(amp_s * 1e3, 3),
            "phi_deg": round(math.degrees(phi_s) % 360.0, 1),
            "phi_err_deg": round(math.degrees(sig_phi_rad), 1),
        })

    # Gaia DR4 G EpochPhotometry targeted confirmation & 12-year phase alignment!
    eph_g = np.array(bundle["gaia_epoch_photometry"]["g"]["rows_t_rel_err"], dtype=float)
    t_g_btjd_tdb = gaia_tcb_to_btjd_tdb(eph_g[:, 0])
    t_g_btjd_tcb = eph_g[:, 0] + GAIA_TO_BTJD  # without TCB->TDB for explicit control comparison!
    y_g = eph_g[:, 1]
    e_g = eph_g[:, 2]
    T0_SHARED = 3000.0
    n_g = len(t_g_btjd_tdb)
    ag1 = 2.0 * np.pi * (0.5 * F0_REF) * (t_g_btjd_tdb - T0_SHARED)
    ag2 = 2.0 * np.pi * F0_REF * (t_g_btjd_tdb - T0_SHARED)
    Xg0 = np.ones((n_g, 1))
    Xg2 = np.column_stack([np.ones(n_g), np.cos(ag2), np.sin(ag2)])
    Xg12 = np.column_stack([np.ones(n_g), np.cos(ag1), np.sin(ag1), np.cos(ag2), np.sin(ag2)])
    _, _, _, cg0 = fit_wls(Xg0, y_g, e_g)
    bg2, _, _, cg2 = fit_wls(Xg2, y_g, e_g)
    bg12, covg12, resg12, cg12 = fit_wls(Xg12, y_g, e_g)
    rchi2_g_null = cg0 / (n_g - 1)
    rchi2_g_2 = cg2 / (n_g - 3)
    rchi2_g_post = cg12 / (n_g - 5)
    dc_g_scaled = (cg0 - cg12) / rchi2_g_post
    f_g_12 = ((cg0 - cg12) / 4.0) / rchi2_g_post
    p_g_f12, z_g_f12 = f_test_p_z(f_g_12, 4, n_g - 5)
    _, z_g_chi2_4 = chi2_sf_p_z(dc_g_scaled, 4)
    f_g_2 = ((cg0 - cg2) / 2.0) / rchi2_g_2
    p_g_f2, z_g_f2 = f_test_p_z(f_g_2, 2, n_g - 3)

    # Exact Gaia G phase errors (rescaled by rchi2_g_post)
    covg12_cal = covg12 * rchi2_g_post
    a1g, b1g, a2g, b2g = [float(bg12[i]) for i in (1, 2, 3, 4)]
    amp1g = math.hypot(a1g, b1g); amp2g = math.hypot(a2g, b2g)
    g1_vec = np.array([-b1g, a1g]) / (amp1g * amp1g)
    g2_vec = np.array([-b2g, a2g]) / (amp2g * amp2g)
    sig_phi1g_rad = math.sqrt(float(g1_vec @ covg12_cal[1:3, 1:3] @ g1_vec))
    sig_phi2g_rad = math.sqrt(float(g2_vec @ covg12_cal[3:5, 3:5] @ g2_vec))

    # TESS 2x and 1x phases transported to T0_SHARED = 3000.0 + exact TESS phase errors
    cov0_t = np.linalg.inv(M0)
    g2t_vec = np.array([-b0_t, a0_t]) / (a0_t * a0_t + b0_t * b0_t)
    sig_phi2t_rad = math.sqrt(float(g2t_vec @ cov0_t @ g2t_vec))
    cov1_t = np.linalg.inv(M1)
    g1t_vec = np.array([-b1_t, a1_t]) / (a1_t * a1_t + b1_t * b1_t)
    sig_phi1t_rad = math.sqrt(float(g1t_vec @ cov1_t @ g1t_vec))

    phi2_tess_sh = (phi0_tess_t0g - 2.0 * np.pi * F0_REF * (T0_SHARED - T0_G)) % (2.0 * math.pi)
    phi2_gaia_sh = math.atan2(b2g, a2g) % (2.0 * math.pi)
    dphi2_deg = ((math.degrees(phi2_gaia_sh - phi2_tess_sh) + 180.0) % 360.0) - 180.0
    dphi2_err_deg = math.degrees(math.hypot(sig_phi2g_rad, sig_phi2t_rad))
    dphi2_s = (dphi2_deg / 360.0) * (DAY_S / F0_REF)

    # Compare WITHOUT TCB->TDB (raw TCB) to verify relativistic clock shift cuts offset in half!
    ag2_tcb = 2.0 * np.pi * F0_REF * (t_g_btjd_tcb - T0_SHARED)
    bg2_tcb, _, _, _ = fit_wls(np.column_stack([np.ones(n_g), np.cos(ag2_tcb), np.sin(ag2_tcb)]), y_g, e_g)
    phi2_gaia_tcb = math.atan2(float(bg2_tcb[2]), float(bg2_tcb[1])) % (2.0 * math.pi)
    dphi2_raw_tcb_deg = ((math.degrees(phi2_gaia_tcb - phi2_tess_sh) + 180.0) % 360.0) - 180.0

    # 1x fundamental Gaia vs TESS phase comparison (disclosed transparently!)
    phi1_tess_sh = (phi1_tess_t0g - 2.0 * np.pi * (0.5 * F0_REF) * (T0_SHARED - T0_G)) % (2.0 * math.pi)
    phi1_gaia_sh = math.atan2(b1g, a1g) % (2.0 * math.pi)
    dphi1_deg = ((math.degrees(phi1_gaia_sh - phi1_tess_sh) + 180.0) % 360.0) - 180.0
    dphi1_err_deg = math.degrees(math.hypot(sig_phi1g_rad, sig_phi1t_rad))
    dphi1_s = (dphi1_deg / 360.0) * (2.0 * DAY_S / F0_REF)

    # Rigorous 10-epoch (Gaia G + 9 TESS sectors) quadratic WLS fit for (phi0, df, fdot) -> exact Pdot!
    t_g_mid = float(np.median(t_g_btjd_tdb))
    epoch_times_all_d = np.array([t_g_mid - T0_G] + [0.5 * (si["btjd_min"] + si["btjd_max"]) - T0_G for si in sec_info])
    epoch_phi_all_cyc = np.array([dphi2_deg / 360.0] + epoch_phi_cyc)
    epoch_err_all_cyc = np.array([math.degrees(sig_phi2g_rad) / 360.0] + epoch_phi_err_cyc)
    # Model: phi_2x(t) = c0 + df_2x * dt_d + 0.5 * fdot_2x * dt_d^2 (cycles)
    # Note: phase in cos(2pi*f*dt - phi) means increasing f_true = f_ref + df gives phi_obs = -df * dt!
    # We fit sign-consistently: d(phi_obs)/dt = -df, d^2(phi_obs)/dt^2 = -fdot_2x!
    dt_s = epoch_times_all_d * DAY_S
    X_quad = np.column_stack([np.ones(len(dt_s)), -dt_s, -0.5 * dt_s * dt_s])
    b_q, cov_q, _, c_q = fit_wls(X_quad, epoch_phi_all_cyc, epoch_err_all_cyc)
    df2_hz = float(b_q[1])
    fdot2_hz_s = float(b_q[2])
    fdot2_err_hz_s = math.sqrt(float(cov_q[2, 2]))
    # Convert 2x frequency derivative to fundamental spin P_spin = 2 / f_2x -> Pdot = -2 * fdot_2x / f_2x^2 = -0.5 * P_spin^2 * fdot_2x
    P_spin_s = 2.0 * DAY_S / F0_REF
    pdot_s_s = -0.5 * (P_spin_s ** 2) * fdot2_hz_s
    pdot_err_s_s = 0.5 * (P_spin_s ** 2) * fdot2_err_hz_s
    pdot_3sig_upper = abs(pdot_s_s) + 3.0 * pdot_err_s_s

    dt_span_12yr_d = float(b_t.max() - t_g_btjd_tdb.min())
    dt_med_d = float(np.median(b_t) - t_g_mid)
    f0_12yr_refined = F0_REF + (dphi2_deg / 360.0) / dt_med_d

    # Gaia G post-spin 12.615 d photometric check vs 1,000 control periods
    e_g_cal = e_g * math.sqrt(rchi2_g_post)
    def gaia_g_orb_dc(P_val):
        phi = 2.0 * np.pi * (t_g_btjd_tdb - 936.875) / P_val
        X = np.column_stack([Xg12, np.cos(phi), np.sin(phi)])
        b, _, _, c1 = fit_wls(X, y_g, e_g_cal)
        c0 = float(np.sum((resg12 / e_g_cal) ** 2))
        return c0 - c1, math.hypot(float(b[-2]), float(b[-1])) * 1e3

    dc_g_orb, amp_g_orb = gaia_g_orb_dc(P_GAIA)
    fc_g = np.linspace(1.0 / 40.0, 1.0 / 3.0, 1000)
    fc_g = fc_g[np.abs(fc_g - 1.0 / P_GAIA) > 0.005]
    dcs_g_ctrl = np.array([gaia_g_orb_dc(1.0 / fc)[0] for fc in fc_g])
    p_emp_g_orb = float((np.sum(dcs_g_ctrl >= dc_g_orb) + 1) / (len(dcs_g_ctrl) + 1))

    # Gaia BP & RP exact 2-dof check (disclosing non-significance!)
    gaia_bp_rp_2x = {}
    for band in ["bp", "rp"]:
        arr_b = np.array(bundle["gaia_epoch_photometry"][band]["rows_t_rel_err"], dtype=float)
        tb = gaia_tcb_to_btjd_tdb(arr_b[:, 0]); yb = arr_b[:, 1]; eb = arr_b[:, 2]
        ab2 = 2.0 * np.pi * F0_REF * (tb - T0_SHARED)
        c0b = fit_wls(np.ones((len(tb), 1)), yb, eb)[3]
        bb2, _, _, c2b = fit_wls(np.column_stack([np.ones(len(tb)), np.cos(ab2), np.sin(ab2)]), yb, eb)
        rcb = c2b / (len(tb) - 3)
        dc_sc = (c0b - c2b) / rcb
        pb, zb = chi2_sf_p_z(dc_sc, 2)
        phib = math.atan2(float(bb2[2]), float(bb2[1])) % (2.0 * math.pi)
        dphib = ((math.degrees(phib - phi2_tess_sh) + 180.0) % 360.0) - 180.0
        gaia_bp_rp_2x[band] = {
            "n_clean": int(len(tb)),
            "amp_2x_ppt": round(math.hypot(float(bb2[1]), float(bb2[2])) * 1e3, 3),
            "dchi2_scaled": round(dc_sc, 2),
            "p_chi2_2dof": round(pb, 4),
            "z_chi2_2dof": round(zb, 2),
            "phi_minus_tess_deg": round(dphib, 1),
        }

    clock_res = {
        "tess_8yr_n_raw_pts": int(td["n_raw_points_total"]),
        "tess_8yr_n_blocks": int(len(blk2)),
        "tess_8yr_n_sectors": len(sec_info),
        "tess_2x_freq_d": F0_REF,
        "tess_2x_period_s": round(DAY_S / F0_REF, 5),
        "tess_2x_dchi2_cal": round(dc0_tess, 2),
        "tess_2x_z_chi2_2dof": round(z_tess2, 2),
        "tess_2x_amp_corr_ppt": round(amp0_tess_ppt, 4),
        "tess_1x_period_s": round(P_spin_s, 5),
        "tess_1x_period_min": round(2.0 * 1440.0 / F0_REF, 6),
        "tess_1x_period_hr": round(2.0 * 24.0 / F0_REF, 7),
        "tess_1x_dchi2_cal": round(dc1_tess, 2),
        "tess_1x_p_chi2_2dof": round(p_tess1, 5),
        "tess_1x_z_chi2_2dof": round(z_tess1, 2),
        "tess_1x_amp_corr_ppt": round(math.hypot(a1_t, b1_t) * 1e3, 4),
        "per_sector_clock": per_sector_clock,
        "gaia_g_targeted_confirmation": {
            "n_clean": n_g,
            "btjd_min": round(float(t_g_btjd_tdb.min()), 2),
            "btjd_max": round(float(t_g_btjd_tdb.max()), 2),
            "rchi2_null": round(rchi2_g_null, 2),
            "rchi2_post_1x2x": round(rchi2_g_post, 2),
            "dchi2_raw_1x2x": round(cg0 - cg12, 2),
            "dchi2_scaled_1x2x": round(dc_g_scaled, 2),
            "f_stat_4_127": round(f_g_12, 2),
            "p_f_exact_1x2x": float(f"{p_g_f12:.2e}"),
            "z_f_exact_1x2x": round(z_g_f12, 2),
            "z_chi2_4dof_1x2x": round(z_g_chi2_4, 2),
            "f_stat_2x_only_2_129": round(f_g_2, 2),
            "z_f_exact_2x_only": round(z_g_f2, 2),
            "amp_1x_ppt": round(amp1g * 1e3, 3),
            "amp_2x_ppt": round(amp2g * 1e3, 3),
            "phi_2x_btjd3000_deg": round(math.degrees(phi2_gaia_sh), 1),
            "tess_phi_2x_btjd3000_deg": round(math.degrees(phi2_tess_sh), 1),
            "gaia_minus_tess_2x_tdb_deg": round(dphi2_deg, 1),
            "gaia_minus_tess_2x_err_deg": round(dphi2_err_deg, 1),
            "gaia_minus_tess_2x_tdb_s": round(dphi2_s, 1),
            "gaia_minus_tess_2x_raw_tcb_deg": round(dphi2_raw_tcb_deg, 1),
            "gaia_minus_tess_1x_deg": round(dphi1_deg, 1),
            "gaia_minus_tess_1x_err_deg": round(dphi1_err_deg, 1),
            "gaia_minus_tess_1x_s": round(dphi1_s, 1),
            "gaia_minus_tess_1x_tension_sigma": round(abs(dphi1_deg) / dphi1_err_deg, 2),
            "total_baseline_yr": round(dt_span_12yr_d / 365.25, 2),
            "total_rotations_spanned": int(round(dt_span_12yr_d * 0.5 * F0_REF)),
            "refined_12yr_2x_freq_d": round(f0_12yr_refined, 9),
            "refined_12yr_spin_period_s": round(2.0 * DAY_S / f0_12yr_refined, 6),
            "wls_10epoch_pdot_s_s": float(f"{pdot_s_s:.2e}"),
            "wls_10epoch_pdot_err_s_s": float(f"{pdot_err_s_s:.2e}"),
            "wls_10epoch_pdot_3sig_upper_s_s": float(f"{pdot_3sig_upper:.2e}"),
            "wls_10epoch_quad_chi2_7dof": round(c_q, 2),
            "post_spin_12p615d_phot_amp_ppt": round(amp_g_orb, 3),
            "post_spin_12p615d_phot_dchi2_cal": round(dc_g_orb, 2),
            "post_spin_12p615d_phot_p_emp": round(p_emp_g_orb, 4),
            "gaia_bp_rp_2x_non_detections": gaia_bp_rp_2x,
        },
    }

    # ==========================================================================
    # SECTION 3: TESS 8-YEAR PULSAR-STYLE ROMER LIGHT-TRAVEL-TIME CRUCIBLE
    # ==========================================================================
    k_sc = 2.0 * np.pi * F0_REF / DAY_S
    pC, pS = -k_sc * b0_t, k_sc * a0_t
    mC, mS = a0_t, b0_t

    def blk_lin_eval(mod_list, mask=None):
        idx = slice(None) if mask is None else mask
        yC = b_yC[idx]; yS = b_yS[idx]; CC = b_CC[idx]; SS = b_SS[idx]; CS = b_CS[idx]
        ones = np.ones(len(yC))
        gC = [ones, np.zeros(len(yC))] + [v[idx] * cj for (v, cj, sj) in mod_list]
        gS = [np.zeros(len(yC)), ones] + [v[idx] * sj for (v, cj, sj) in mod_list]
        K = len(gC)
        A = np.zeros((K, K)); rhs = np.zeros(K)
        for i in range(K):
            rhs[i] = float(np.sum(gC[i] * yC + gS[i] * yS))
            for j in range(i, K):
                val = float(np.sum(gC[i] * gC[j] * CC + gS[i] * gS[j] * SS + (gC[i] * gS[j] + gS[i] * gC[j]) * CS))
                A[i, j] = A[j, i] = val
        cov = np.linalg.inv(A)
        beta = cov @ rhs
        return float(beta @ rhs), beta, cov

    def blk_nl_dc(f_val, tc, ts, P_orb, mask=None):
        idx = slice(None) if mask is None else mask
        tt = b_t[idx]
        phi_o = 2.0 * np.pi * (tt - 936.875) / P_orb
        tau_s = tc * np.cos(phi_o) + ts * np.sin(phi_o)
        dpsi = 2.0 * np.pi * (f_val - F0_REF) * (tt - T0_G) - (2.0 * np.pi * f_val / DAY_S) * tau_s
        cd, sd = np.cos(dpsi), np.sin(dpsi)
        yC_r = cd * b_yC[idx] - sd * b_yS[idx]
        yS_r = sd * b_yC[idx] + cd * b_yS[idx]
        CC_r = cd * cd * b_CC[idx] - 2.0 * cd * sd * b_CS[idx] + sd * sd * b_SS[idx]
        SS_r = sd * sd * b_CC[idx] + 2.0 * cd * sd * b_CS[idx] + cd * cd * b_SS[idx]
        CS_r = cd * sd * (b_CC[idx] - b_SS[idx]) + (cd * cd - sd * sd) * b_CS[idx]
        cc, ss, cs = float(CC_r.sum()), float(SS_r.sum()), float(CS_r.sum())
        cW, sW = float(yC_r.sum()), float(yS_r.sum())
        det = cc * ss - cs * cs
        a = (ss * cW - cs * sW) / det
        b = (-cs * cW + cc * sW) / det
        return a * cW + b * sW

    def romer_diagnostics(P_val, phi_node_rad, mask=None):
        phi_o = 2.0 * np.pi * (b_t - 936.875) / P_val
        c_o, s_o = np.cos(phi_o), np.sin(phi_o)
        dc_0, b_0, _ = blk_lin_eval([], mask)
        dc_pm, bp, _ = blk_lin_eval([(c_o, pC, pS), (s_o, pC, pS)], mask)
        dc_am, _, _ = blk_lin_eval([(c_o, mC, mS), (s_o, mC, mS)], mask)
        dc_1d, b1, c1 = blk_lin_eval([(np.sin(phi_o - phi_node_rad), pC, pS)], mask)
        tc_p, ts_p = float(bp[2]), float(bp[3])
        dc_nl = blk_nl_dc(F0_REF, tc_p, ts_p, P_val, mask) - dc_0
        idx = slice(None) if mask is None else mask
        yC = b_yC[idx]; yS = b_yS[idx]; CC = b_CC[idx]; SS = b_SS[idx]; CS = b_CS[idx]
        co_i, so_i = c_o[idx], s_o[idx]
        ones = np.ones(len(yC)); zeros = np.zeros(len(yC))
        sb_out = {}
        for sgn, key in [(-1.0, "minus"), (+1.0, "plus")]:
            gC = [ones, zeros, co_i, sgn * so_i]
            gS = [zeros, ones, -sgn * so_i, co_i]
            A = np.zeros((4, 4)); rhs = np.zeros(4)
            for i in range(4):
                rhs[i] = float(np.sum(gC[i] * yC + gS[i] * yS))
                for j in range(i, 4):
                    val = float(np.sum(gC[i] * gC[j] * CC + gS[i] * gS[j] * SS + (gC[i] * gS[j] + gS[i] * gC[j]) * CS))
                    A[i, j] = A[j, i] = val
            bsb = np.linalg.solve(A, rhs)
            sb_out[key] = (float(bsb @ rhs) - dc_0, math.hypot(float(bsb[2]), float(bsb[3])) * 1e3,
                           math.atan2(float(bsb[3]), float(bsb[2])))
        phi_car = math.atan2(float(b_0[1]), float(b_0[0]))
        sk_phase = ((math.degrees(sb_out["plus"][2] + sb_out["minus"][2] - 2.0 * phi_car) + 180.0) % 360.0) - 180.0
        phi_max = math.degrees(math.atan2(ts_p, tc_p)) % 360.0
        _, z_pm2 = chi2_sf_p_z(dc_pm - dc_0, 2)
        return {
            "P_d": round(P_val, 6),
            "gaia_node_deg": round(math.degrees(phi_node_rad), 2),
            "dc_pm_2dof": round(dc_pm - dc_0, 3),
            "z_chi2_2dof_pm": round(z_pm2, 2),
            "dc_pm_nl_2dof": round(dc_nl, 3),
            "dc_am_2dof": round(dc_am - dc_0, 3),
            "tau_2dof_s": round(math.hypot(tc_p, ts_p), 2),
            "tess_node_deg": round((phi_max - 90.0) % 180.0, 1),
            "dc_1dof_locked": round(dc_1d - dc_0, 3),
            "sigma_1dof_locked": round(math.sqrt(max(0.0, dc_1d - dc_0)), 2),
            "tau_1dof_s": round(float(b1[2]), 2),
            "tau_1dof_err_s": round(math.sqrt(float(c1[2, 2])), 2),
            "lower_sb_dchi2": round(sb_out["minus"][0], 2),
            "lower_sb_amp_ppt": round(sb_out["minus"][1], 3),
            "upper_sb_dchi2": round(sb_out["plus"][0], 2),
            "upper_sb_amp_ppt": round(sb_out["plus"][1], 3),
            "sk_phase_deg": round(sk_phase, 1),
        }

    romer_pgaia = romer_diagnostics(P_GAIA, pnode_cat)

    # Joint Gaia + TESS profile
    Ps_joint = np.linspace(12.560, 12.680, 301)
    best_j_lock = (1e9, 0.0, 0.0, 0.0, None)
    joint_profile_pts = []
    for pv in Ps_joint:
        cg, _, _, png, _, _, _, _ = fit_gaia_circ(float(pv), X5)
        rt = romer_diagnostics(float(pv), png)
        jl = cg - rt["dc_1dof_locked"]
        if jl < best_j_lock[0]:
            best_j_lock = (jl, float(pv), cg, png, rt)
        if 12.600 <= pv <= 12.636 and abs((pv * 1000.0) % 2.0) < 0.08:
            joint_profile_pts.append({
                "P_d": round(float(pv), 4),
                "chi2_gaia_5p": round(cg, 2),
                "dc_tess_pm": round(rt["dc_pm_2dof"], 2),
                "dc_tess_am": round(rt["dc_am_2dof"], 2),
                "dc_tess_1dof": round(rt["dc_1dof_locked"], 2),
                "tau_1dof_s": rt["tau_1dof_s"],
                "joint_chi2_lock": round(jl, 2),
            })

    P_JOINT, CG_JOINT, PNODE_JOINT, romer_pjoint = best_j_lock[1], best_j_lock[2], best_j_lock[3], best_j_lock[4]

    # Exact eccentric-orbit Romer template check (catalog e=0.130 AND raw-CCD best e=0.196)!
    def eccentric_romer_test(P_val, ecc, om_rad, tp_btjd):
        M = 2.0 * np.pi * (b_t - tp_btjd) / P_val
        E = solve_kepler(M, ecc)
        # Exact radial projection z(t) / (a1 sin i) = (cos E - e) sin(om) + sqrt(1-e^2) sin E cos(om)
        z_norm = (np.cos(E) - ecc) * math.sin(om_rad) + math.sqrt(1.0 - ecc * ecc) * np.sin(E) * math.cos(om_rad)
        z_norm -= float(np.mean(z_norm))
        dc_0, _, _ = blk_lin_eval([])
        dc_e, be, ce_m = blk_lin_eval([(z_norm, pC, pS)])
        # Correlation with circular template
        phi_c_ref = np.sin(2.0 * np.pi * (b_t - 936.875) / P_val - pnode_cat)
        r_circ = abs(float(np.corrcoef(z_norm, phi_c_ref)[0, 1]))
        return {
            "P_d": round(P_val, 6), "e": round(ecc, 4), "om_deg": round(math.degrees(om_rad) % 360.0, 2),
            "corr_with_circular": round(r_circ, 4),
            "dc_1dof_ecc": round(dc_e - dc_0, 2),
            "sigma_1dof_ecc": round(math.sqrt(max(0.0, dc_e - dc_0)), 2),
            "tau_1dof_ecc_s": round(abs(float(be[2])), 2),
            "tau_1dof_ecc_err_s": round(math.sqrt(float(ce_m[2, 2])), 2),
        }

    ecc_romer_checks = {
        "gaia_catalog_e0p130": eccentric_romer_test(P_GAIA, E_GAIA, OM_GAIA_RAD, TP_GAIA_BTJD),
        "raw_ccd_best_e0p196": eccentric_romer_test(pe, ee, om_el_rad, tpe),
    }

    # Per-sector free amplitude A_k (10p) AND pure intra-sector 18p (9 free amps + 9 free phases!) stress tests
    phi_c = math.atan2(b0_t, a0_t)
    c_ph, s_ph = math.cos(phi_c), math.sin(phi_c)
    A_per_sec = np.zeros(len(sec_info))
    a_sec_arr = np.zeros(len(sec_info))
    b_sec_arr = np.zeros(len(sec_info))
    for i_s in range(len(sec_info)):
        ms = (b_sec == i_s)
        Ms = np.array([[b_CC[ms].sum(), b_CS[ms].sum()], [b_CS[ms].sum(), b_SS[ms].sum()]])
        vs = np.array([b_yC[ms].sum(), b_yS[ms].sum()])
        a_s, b_s = np.linalg.solve(Ms, vs)
        a_sec_arr[i_s], b_sec_arr[i_s] = a_s, b_s
        num = float(np.sum(c_ph * b_yC[ms] + s_ph * b_yS[ms]))
        den = float(np.sum(c_ph * c_ph * b_CC[ms] + s_ph * s_ph * b_SS[ms] + 2.0 * c_ph * s_ph * b_CS[ms]))
        A_per_sec[i_s] = num / den
    A_blk = A_per_sec[b_sec]

    def solve_gram(gC, gS):
        K = len(gC)
        A = np.zeros((K, K)); rhs = np.zeros(K)
        for i in range(K):
            rhs[i] = float(np.sum(gC[i] * b_yC + gS[i] * b_yS))
            for j in range(i, K):
                val = float(np.sum(gC[i] * gC[j] * b_CC + gS[i] * gS[j] * b_SS + (gC[i] * gS[j] + gS[i] * gC[j]) * b_CS))
                A[i, j] = A[j, i] = val
        cov = np.linalg.inv(A)
        beta = cov @ rhs
        return float(beta @ rhs), beta, cov

    def per_sector_amp_check(P_val, phi_node_rad):
        gC_b = [((b_sec == i).astype(float) * c_ph) for i in range(len(sec_info))] + [A_blk * (-s_ph)]
        gS_b = [((b_sec == i).astype(float) * s_ph) for i in range(len(sec_info))] + [A_blk * c_ph]
        dc_b, _, _ = solve_gram(gC_b, gS_b)
        phi_o = 2.0 * np.pi * (b_t - 936.875) / P_val
        c_o, s_o = np.cos(phi_o), np.sin(phi_o)
        s_lock = np.sin(phi_o - phi_node_rad)
        dc_pm, _, _ = solve_gram(gC_b + [k_sc * A_blk * (-s_ph) * c_o, k_sc * A_blk * (-s_ph) * s_o],
                                 gS_b + [k_sc * A_blk * c_ph * c_o, k_sc * A_blk * c_ph * s_o])
        dc_am, _, _ = solve_gram(gC_b + [A_blk * c_ph * c_o, A_blk * c_ph * s_o],
                                 gS_b + [A_blk * s_ph * c_o, A_blk * s_ph * s_o])
        dc_1d, b1, c1 = solve_gram(gC_b + [k_sc * A_blk * (-s_ph) * s_lock],
                                   gS_b + [k_sc * A_blk * c_ph * s_lock])
        return {
            "dc_pm_2dof": round(dc_pm - dc_b, 2),
            "dc_am_2dof": round(dc_am - dc_b, 2),
            "dc_1dof_locked": round(dc_1d - dc_b, 2),
            "sigma_1dof_locked": round(math.sqrt(max(0.0, dc_1d - dc_b)), 2),
            "tau_1dof_s": round(float(b1[-1]), 2),
            "tau_1dof_err_s": round(math.sqrt(float(c1[-1, -1])), 2),
        }

    def intra_sector_18p_check(P_val, phi_node_rad):
        """Pure intra-sector test: 9 free amplitudes + 9 free phases (18 baseline params), ZERO inter-sector coherence!"""
        gC_18 = [(b_sec == i).astype(float) for i in range(len(sec_info))] + [np.zeros(len(b_t)) for _ in range(len(sec_info))]
        gS_18 = [np.zeros(len(b_t)) for _ in range(len(sec_info))] + [(b_sec == i).astype(float) for i in range(len(sec_info))]
        dc_b, _, _ = solve_gram(gC_18, gS_18)
        # Per-sector local phase derivative u_pm,s = k_sc * (a_s * S - b_s * C)
        pC_loc = -k_sc * b_sec_arr[b_sec]
        pS_loc = k_sc * a_sec_arr[b_sec]
        mC_loc = a_sec_arr[b_sec]
        mS_loc = b_sec_arr[b_sec]
        phi_o = 2.0 * np.pi * (b_t - 936.875) / P_val
        c_o, s_o = np.cos(phi_o), np.sin(phi_o)
        s_lock = np.sin(phi_o - phi_node_rad)
        dc_1d, b1, c1 = solve_gram(gC_18 + [pC_loc * s_lock], gS_18 + [pS_loc * s_lock])
        dc_am, _, _ = solve_gram(gC_18 + [mC_loc * c_o, mC_loc * s_o], gS_18 + [mS_loc * c_o, mS_loc * s_o])
        # Count how many of the 9 individual sectors have positive 1-dof tau independently!
        n_pos = 0
        per_s_tau = []
        for i_s, si in enumerate(sec_info):
            ms = (b_sec == i_s)
            rs = romer_diagnostics(P_val, phi_node_rad, ms)
            if rs["tau_1dof_s"] > 0:
                n_pos += 1
            per_s_tau.append({"sector": si["sector"], "tau_1dof_s": rs["tau_1dof_s"], "tau_err_s": rs["tau_1dof_err_s"]})
        return {
            "dc_1dof_locked_18p": round(dc_1d - dc_b, 2),
            "sigma_1dof_locked_18p": round(math.sqrt(max(0.0, dc_1d - dc_b)), 2),
            "tau_1dof_18p_s": round(float(b1[-1]), 2),
            "tau_1dof_18p_err_s": round(math.sqrt(float(c1[-1, -1])), 2),
            "dc_am_2dof_18p": round(dc_am - dc_b, 2),
            "n_sectors_positive_out_of_9": n_pos,
            "per_sector_1dof_tau": per_s_tau,
        }

    per_sec_free_amp = {
        "P_gaia": per_sector_amp_check(P_GAIA, pnode_cat),
        "P_joint": per_sector_amp_check(P_JOINT, PNODE_JOINT),
    }
    intra_sector_18p = {
        "P_gaia": intra_sector_18p_check(P_GAIA, pnode_cat),
        "P_joint": intra_sector_18p_check(P_JOINT, PNODE_JOINT),
    }

    # Split-half TESS consistency (2018-2023 vs 2025-2026)
    m_h1 = b_t < 3500.0
    m_h2 = b_t >= 3500.0
    split_half_tess = {
        "P_gaia": {
            "half1_2018_2023": romer_diagnostics(P_GAIA, pnode_cat, m_h1),
            "half2_2025_2026": romer_diagnostics(P_GAIA, pnode_cat, m_h2),
        },
        "P_joint": {
            "half1_2018_2023": romer_diagnostics(P_JOINT, PNODE_JOINT, m_h1),
            "half2_2025_2026": romer_diagnostics(P_JOINT, PNODE_JOINT, m_h2),
        },
    }

    # Leave-One-Sector-Out (LOSO) jackknife
    loso_tess = {}
    for lbl, pv, pnv in [("P_gaia", P_GAIA, pnode_cat), ("P_joint", P_JOINT, PNODE_JOINT)]:
        rows_l = []
        for i_s, si in enumerate(sec_info):
            rl = romer_diagnostics(pv, pnv, b_sec != i_s)
            rows_l.append({
                "dropped_sector": si["sector"],
                "dc_pm_2dof": rl["dc_pm_2dof"],
                "dc_1dof_locked": rl["dc_1dof_locked"],
                "tau_1dof_s": rl["tau_1dof_s"],
                "tau_1dof_err_s": rl["tau_1dof_err_s"],
            })
        loso_tess[lbl] = {
            "min_dc_pm_2dof": round(min(r["dc_pm_2dof"] for r in rows_l), 2),
            "min_dc_1dof_locked": round(min(r["dc_1dof_locked"] for r in rows_l), 2),
            "tau_1dof_min_s": round(min(r["tau_1dof_s"] for r in rows_l), 2),
            "tau_1dof_max_s": round(max(r["tau_1dof_s"] for r in rows_l), 2),
            "per_sector": rows_l,
        }

    # 2,000-control-period empirical null (P = 3 to 40 d, excluding +/- 0.005 d^-1 around 1/P_GAIA)
    rng = np.random.default_rng(42)
    f_ctrl = np.linspace(1.0 / 40.0, 1.0 / 3.0, 2000)
    f_ctrl = f_ctrl[np.abs(f_ctrl - 1.0 / P_GAIA) > 0.005]
    rand_phi = rng.uniform(0.0, math.pi, size=len(f_ctrl))
    w_yP = pC * b_yC + pS * b_yS
    w_PP = pC * pC * b_CC + pS * pS * b_SS + 2.0 * pC * pS * b_CS
    w_CP = pC * b_CC + pS * b_CS; w_SP = pC * b_CS + pS * b_SS
    w_yM = mC * b_yC + mS * b_yS
    w_MM = mC * mC * b_CC + mS * mS * b_SS + 2.0 * mC * mS * b_CS
    w_CM = mC * b_CC + mS * b_CS; w_SM = mC * b_CS + mS * b_SS
    CC0, SS0, CS0 = float(b_CC.sum()), float(b_SS.sum()), float(b_CS.sum())
    yC0, yS0 = float(b_yC.sum()), float(b_yS.sum())

    def fast_ctrl_gains(fc_arr, phi_arr):
        n_c = len(fc_arr)
        g2 = np.zeros(n_c); g1 = np.zeros(n_c); gam = np.zeros(n_c)
        dt_o = b_t - 936.875
        for k in range(n_c):
            phi = 2.0 * np.pi * dt_o * fc_arr[k]
            co = np.cos(phi); so = np.sin(phi)
            Ap = np.array([
                [CC0, CS0, float(co @ w_CP), float(so @ w_CP)],
                [CS0, SS0, float(co @ w_SP), float(so @ w_SP)],
                [0.0, 0.0, float((co * co) @ w_PP), float((co * so) @ w_PP)],
                [0.0, 0.0, 0.0, float((so * so) @ w_PP)],
            ])
            Ap[2, 0] = Ap[0, 2]; Ap[3, 0] = Ap[0, 3]; Ap[2, 1] = Ap[1, 2]; Ap[3, 1] = Ap[1, 3]; Ap[3, 2] = Ap[2, 3]
            rhsp = np.array([yC0, yS0, float(co @ w_yP), float(so @ w_yP)])
            g2[k] = float(np.linalg.solve(Ap, rhsp) @ rhsp) - dc0_tess
            slk = np.sin(phi - phi_arr[k])
            A1 = np.array([[CC0, CS0, float(slk @ w_CP)], [CS0, SS0, float(slk @ w_SP)], [0.0, 0.0, float((slk * slk) @ w_PP)]])
            A1[2, 0] = A1[0, 2]; A1[2, 1] = A1[1, 2]
            rhs1 = np.array([yC0, yS0, float(slk @ w_yP)])
            g1[k] = float(np.linalg.solve(A1, rhs1) @ rhs1) - dc0_tess
            Aa = np.array([
                [CC0, CS0, float(co @ w_CM), float(so @ w_CM)],
                [CS0, SS0, float(co @ w_SM), float(so @ w_SM)],
                [0.0, 0.0, float((co * co) @ w_MM), float((co * so) @ w_MM)],
                [0.0, 0.0, 0.0, float((so * so) @ w_MM)],
            ])
            Aa[2, 0] = Aa[0, 2]; Aa[3, 0] = Aa[0, 3]; Aa[2, 1] = Aa[1, 2]; Aa[3, 1] = Aa[1, 3]; Aa[3, 2] = Aa[2, 3]
            rhsa = np.array([yC0, yS0, float(co @ w_yM), float(so @ w_yM)])
            gam[k] = float(np.linalg.solve(Aa, rhsa) @ rhsa) - dc0_tess
        return g2, g1, gam

    g_2dof, g_1dof, g_am = fast_ctrl_gains(f_ctrl, rand_phi)
    g_tess_orb = float(fast_ctrl_gains(np.array([1.0 / 13.70]), np.array([0.0]))[0][0])

    n2_gaia = int(np.sum(g_2dof >= romer_pgaia["dc_pm_2dof"]))
    n1_gaia = int(np.sum(g_1dof >= romer_pgaia["dc_1dof_locked"]))
    n2_joint = int(np.sum(g_2dof >= romer_pjoint["dc_pm_2dof"]))
    n1_joint = int(np.sum(g_1dof >= romer_pjoint["dc_1dof_locked"]))
    p1_gaia_emp = (n1_gaia + 1) / (len(f_ctrl) + 1)
    p1_joint_emp = (n1_joint + 1) / (len(f_ctrl) + 1)

    emp_null = {
        "n_control_periods": int(len(f_ctrl)),
        "period_range_d": [3.0, 40.0],
        "pm_2dof_median": round(float(np.median(g_2dof)), 2),
        "pm_2dof_p95": round(float(np.percentile(g_2dof, 95)), 2),
        "pm_2dof_p99": round(float(np.percentile(g_2dof, 99)), 2),
        "pm_2dof_max": round(float(np.max(g_2dof)), 2),
        "pm_1dof_median": round(float(np.median(g_1dof)), 2),
        "pm_1dof_p95": round(float(np.percentile(g_1dof, 95)), 2),
        "pm_1dof_p99": round(float(np.percentile(g_1dof, 99)), 2),
        "pm_1dof_max": round(float(np.max(g_1dof)), 2),
        "am_2dof_median": round(float(np.median(g_am)), 2),
        "am_2dof_p95": round(float(np.percentile(g_am, 95)), 2),
        "tess_spacecraft_13p70d_pm_2dof": round(g_tess_orb, 2),
        "P_gaia_pm_2dof_exceed": n2_gaia,
        "P_gaia_pm_2dof_p_emp": round((n2_gaia + 1) / (len(f_ctrl) + 1), 4),
        "P_gaia_1dof_exceed": n1_gaia,
        "P_gaia_1dof_p_emp": round(p1_gaia_emp, 4),
        "P_gaia_1dof_z_emp": round(log_p_to_z_2sided(math.log(p1_gaia_emp)), 2),
        "P_joint_pm_2dof_exceed": n2_joint,
        "P_joint_pm_2dof_p_emp_single_trial": round((n2_joint + 1) / (len(f_ctrl) + 1), 4),
        "P_joint_1dof_exceed": n1_joint,
        "P_joint_1dof_p_emp_single_trial": round(p1_joint_emp, 4),
        "P_joint_1dof_z_emp_single_trial": round(log_p_to_z_2sided(math.log(p1_joint_emp)), 2),
    }

    def binned_oc_curve(P_val, phi_node_rad, n_bins=8):
        phi_rel = ((b_t - 936.875) / P_val - phi_node_rad / (2.0 * math.pi)) % 1.0
        edges = np.linspace(0.0, 1.0, n_bins + 1)
        bins_out = []
        for ib in range(n_bins):
            mb = (phi_rel >= edges[ib]) & (phi_rel < edges[ib + 1])
            num = float(np.sum(w_yP[mb]) - a0_t * np.sum(w_CP[mb]) - b0_t * np.sum(w_SP[mb]))
            den = float(np.sum(w_PP[mb]))
            bins_out.append({
                "phase_center": round(0.5 * (edges[ib] + edges[ib + 1]), 4),
                "n_blocks": int(np.sum(mb)),
                "tau_s": round(num / den, 2),
                "tau_err_s": round(1.0 / math.sqrt(den), 2),
            })
        return bins_out

    oc_bins_pgaia = binned_oc_curve(P_GAIA, pnode_cat, 8)
    oc_bins_pjoint = binned_oc_curve(P_JOINT, PNODE_JOINT, 8)

    # ==========================================================================
    # SECTION 4: DOUBLE WHITE DWARF VS DARK BROWN DWARF PHYSICAL INFERENCE
    # ==========================================================================
    P_s = P_GAIA * DAY_S
    a0_cat_mas = float(nss_cat["semi_major_axis_mas"])
    inc_ellip_deg = float(nss_cat["inclination_deg"])

    def model_row(name, m1, m2, dark_only=False):
        mtot = m1 + m2
        a_rel_au = (mtot * (P_GAIA / 365.25) ** 2) ** (1.0 / 3.0)
        a_rel_mas = a_rel_au * PLX_DR4
        q = m2 / m1
        fq = q / (1.0 + q)
        df_req = a0_cat_mas / a_rel_mas
        if dark_only:
            l_roots = [0.0]
            a0_pred_mas = a_rel_mas * fq
        else:
            fl1 = fq - df_req; fl2 = fq + df_req
            l_roots = [round(fl1 / (1.0 - fl1), 3), round(fl2 / (1.0 - fl2), 3)]
            a0_pred_mas = a0_cat_mas
        a1_au = a_rel_au * fq
        tau_37 = (a1_au * AU_M * math.sin(math.radians(inc_ellip_deg))) / C_SI
        tau_42 = (a1_au * AU_M * math.sin(math.radians(inc_cat))) / C_SI
        k1_37 = (2.0 * math.pi * C_SI / P_s) * tau_37 / 1000.0
        k1_42 = (2.0 * math.pi * C_SI / P_s) * tau_42 / 1000.0
        a_m = a_rel_au * AU_M
        t_gw_yr = (5.0 / 256.0) * (C_SI**5 * a_m**4) / (G_SI**3 * (m1 * M_SUN) * (m2 * M_SUN) * (mtot * M_SUN)) / (365.25 * DAY_S)
        return {
            "model": name, "m1_msun": m1, "m2_msun": m2,
            "a_rel_au": round(a_rel_au, 5), "a_rel_mas": round(a_rel_mas, 3),
            "photocenter_frac": round(df_req, 4),
            "flux_ratio_l_F2_over_F1": l_roots,
            "a0_pred_mas": round(a0_pred_mas, 4),
            "tau_romer_i37_s": round(tau_37, 2), "tau_romer_i42_s": round(tau_42, 2),
            "K1_i37_kms": round(k1_37, 2), "K1_i42_kms": round(k1_42, 2),
            "dRV_pp_i37_kms": round(2.0 * k1_37, 1), "dRV_pp_i42_kms": round(2.0 * k1_42, 1),
            "t_gw_merger_yr": float(f"{t_gw_yr:.2e}"),
        }

    def solve_dark_m2(m1):
        m2 = 0.02
        for _ in range(30):
            a_rel_mas = ((m1 + m2) * (P_GAIA / 365.25) ** 2) ** (1.0 / 3.0) * PLX_DR4
            m2 = m1 * (a0_cat_mas / a_rel_mas) / (1.0 - a0_cat_mas / a_rel_mas)
        return m2

    m2_bd_043 = solve_dark_m2(0.43)
    m2_bd_060 = solve_dark_m2(0.60)
    phys_models = [
        model_row("Dark BD + 0.43 M_sun WD (l=0)", 0.43, round(m2_bd_043, 5), dark_only=True),
        model_row("Dark BD + 0.60 M_sun WD (l=0)", 0.60, round(m2_bd_060, 5), dark_only=True),
        model_row("Equal-mass DWD (0.55 + 0.55 M_sun)", 0.55, 0.55),
        model_row("Canonical CO DWD (0.60 + 0.60 M_sun)", 0.60, 0.60),
        model_row("Magnetic+DC DWD (0.65 + 0.55 M_sun)", 0.65, 0.55),
        model_row("Heavy Mag+DC DWD (0.70 + 0.55 M_sun)", 0.70, 0.55),
        model_row("He/CO + CO DWD (0.50 + 0.65 M_sun)", 0.50, 0.65),
    ]

    tau_bd = phys_models[1]["tau_romer_i37_s"]
    z_vs_bd_pgaia = (abs(romer_pgaia["tau_1dof_s"]) - tau_bd) / romer_pgaia["tau_1dof_err_s"]
    z_vs_bd_pjoint = (abs(romer_pjoint["tau_1dof_s"]) - tau_bd) / romer_pjoint["tau_1dof_err_s"]
    K1_obs_pgaia = (2.0 * math.pi * C_SI / P_s) * romer_pgaia["tau_1dof_s"] / 1000.0
    K1_obs_pgaia_err = (2.0 * math.pi * C_SI / P_s) * romer_pgaia["tau_1dof_err_s"] / 1000.0
    K1_obs_pjoint = (2.0 * math.pi * C_SI / (P_JOINT * DAY_S)) * romer_pjoint["tau_1dof_s"] / 1000.0
    K1_obs_pjoint_err = (2.0 * math.pi * C_SI / (P_JOINT * DAY_S)) * romer_pjoint["tau_1dof_err_s"] / 1000.0

    # 2026-2027 RV ephemeris WITH exact propagated Gaia period uncertainty!
    n0 = math.ceil((2461394.5 - t_node_bjd) / P_GAIA)
    rv_ephem = []
    for k in range(5):
        cyc = n0 + k
        jd_a = t_node_bjd + cyc * P_GAIA
        sigma_t_d = cyc * P_GAIA_ERR
        sigma_phi_deg = 360.0 * sigma_t_d / P_GAIA
        delta_pjoint_d = cyc * (P_JOINT - P_GAIA)
        rv_ephem.append({
            "cycle": cyc,
            "node_A_bjd": round(jd_a, 3),
            "node_B_bjd": round(jd_a + 0.5 * P_GAIA, 3),
            "ephem_sigma_d": round(sigma_t_d, 3),
            "ephem_sigma_deg": round(sigma_phi_deg, 1),
            "pjoint_minus_pgaia_d": round(delta_pjoint_d, 3),
        })

    abs_g = meta["gaia_dr4_source"]["abs_g_mag"]
    overlum_da = round(MONTREAL_0P6_DA_MG - abs_g, 2)
    flux_excess_da = round(10.0 ** (overlum_da / 2.5), 2)

    results = {
        "target": {
            "name": meta["target_name"],
            "source_id": meta["source_id"],
            "tic_id": meta["tic_id"],
            "ra_deg": meta["ra_deg"],
            "dec_deg": meta["dec_deg"],
            "l_deg": meta["l_deg"],
            "b_deg": meta["b_deg"],
            "parallax_mas": PLX_DR4,
            "distance_pc": round(D_PC, 3),
            "g_mag": meta["gaia_dr4_source"]["phot_g_mean_mag"],
            "bp_rp": meta["gaia_dr4_source"]["bp_rp"],
            "abs_g_mag": abs_g,
            "montreal_0p6_da_mg_ref": MONTREAL_0P6_DA_MG,
            "overluminosity_vs_0p6_da_mag": overlum_da,
            "flux_excess_vs_0p6_da_ratio": flux_excess_da,
        },
        "gaia_dr4_raw_astrometry": gaia_res,
        "spin_clock_12yr": clock_res,
        "tess_romer_crucible": {
            "at_P_gaia_catalog": romer_pgaia,
            "at_P_joint_best": {
                **romer_pjoint,
                "chi2_gaia_5p": round(CG_JOINT, 2),
                "dchi2_gaia_vs_5p_min": round(CG_JOINT - c5_best, 2),
                "dP_sigma_from_gaia_cat": round((P_JOINT - P_GAIA) / P_GAIA_ERR, 2),
            },
            "eccentric_orbit_romer_checks": ecc_romer_checks,
            "joint_period_profile": joint_profile_pts,
            "per_sector_free_amplitude_10p": per_sec_free_amp,
            "intra_sector_free_amp_and_phase_18p": intra_sector_18p,
            "tess_sap_flux_reference": meta["tess_sap_verification"]["tests"],
            "split_half_2018_2023_vs_2025_2026": split_half_tess,
            "loso_9sector_jackknife": loso_tess,
            "empirical_null_1935_periods": emp_null,
            "binned_oc_8bins_P_gaia": oc_bins_pgaia,
            "binned_oc_8bins_P_joint": oc_bins_pjoint,
        },
        "physical_inference": {
            "dark_bd_mass_m1_0p43_mjup": round(m2_bd_043 * 1047.56, 1),
            "dark_bd_mass_m1_0p60_mjup": round(m2_bd_060 * 1047.56, 1),
            "observed_K1_P_gaia_kms": round(K1_obs_pgaia, 1),
            "observed_K1_P_gaia_err_kms": round(K1_obs_pgaia_err, 1),
            "observed_K1_P_joint_kms": round(K1_obs_pjoint, 1),
            "observed_K1_P_joint_err_kms": round(K1_obs_pjoint_err, 1),
            "z_romer_vs_dark_bd_P_gaia": round(z_vs_bd_pgaia, 2),
            "z_romer_vs_dark_bd_P_joint": round(z_vs_bd_pjoint, 2),
            "models": phys_models,
            "rv_confirmation_ephemeris_2026_2027": rv_ephem,
        },
        "runtime_sec": round(time.time() - t_start, 2),
    }

    with open(OUT_PATH, "w") as fp:
        json.dump(results, fp, indent=2)

    assert gaia_res["n_transits"] == 125 and gaia_res["n_ccds_agis"] == 1094
    assert gaia_res["at_P_gaia_catalog"]["z_chi2_4dof_5p"] > 17.5
    assert gaia_res["at_P_gaia_catalog"]["z_chi2_4dof_27"] > 14.5
    assert clock_res["tess_2x_z_chi2_2dof"] > 12.5
    assert clock_res["gaia_g_targeted_confirmation"]["z_f_exact_1x2x"] > 5.5
    assert romer_pgaia["dc_1dof_locked"] > 6.5 and romer_pgaia["dc_am_2dof"] < 1.0
    assert intra_sector_18p["P_gaia"]["dc_1dof_locked_18p"] > 4.5

    print("=" * 78)
    print("VERIFIED v2.0: WD 0121-429 (LHS 1243 / Gaia DR4 4983839647522981504 / TIC 262548040)")
    print("=" * 78)
    gcat = gaia_res["at_P_gaia_catalog"]
    sh = gaia_res["split_half_dr3_vs_postdr3"]
    print(f"1. Gaia DR4 Raw-CCD Orbit ({n_tr} transits, {gaia_res['n_ccds_agis']} CCDs, 0 corrupt):")
    print(f"   5p: dchi2=+{gcat['dchi2_5p']:.2f} (z_4dof={gcat['z_chi2_4dof_5p']:.2f}sig, rchi2={gcat['rchi2_5p_circ']:.3f}, a0={gcat['a0_5p_mas']:.4f} mas)")
    print(f"   5p+3,5psi: +{gcat['dchi2_35']:.2f} ({gcat['z_chi2_4dof_35']:.2f}sig) | 5p+2-7psi(17p): +{gcat['dchi2_27']:.2f} ({gcat['z_chi2_4dof_27']:.2f}sig, rchi2={gcat['rchi2_27_circ']:.3f})")
    print(f"   Split-half: DR3 +{sh['half1_dchi2']:.1f} ({sh['half1_z_chi2_4dof']:.2f}sig) | Post-DR3 +{sh['half2_dchi2']:.1f} ({sh['half2_z_chi2_4dof']:.2f}sig) | 4-dof TI diff chi2={sh['ti_4dof_diff_chi2']:.2f} (p={sh['ti_4dof_diff_p']:.4f})")
    print(f"2. 12.01-Year Coherent 2x Spin Clock (Gaia DR4 G 2014-2020 + TESS 9 sectors 2018-2026):")
    gc = clock_res["gaia_g_targeted_confirmation"]
    print(f"   TESS 2x (6.3686 min): dchi2={clock_res['tess_2x_dchi2_cal']:.2f} (z_2dof={clock_res['tess_2x_z_chi2_2dof']:.2f}sig) | 1x (12.7373 min): {clock_res['tess_1x_dchi2_cal']:.2f} (z_2dof={clock_res['tess_1x_z_chi2_2dof']:.2f}sig)")
    print(f"   Gaia G targeted 1x+2x (N={gc['n_clean']}): F(4,127)={gc['f_stat_4_127']:.2f} (z_F={gc['z_f_exact_1x2x']:.2f}sig, p={gc['p_f_exact_1x2x']:.2e}); 2x TCB->TDB cuts diff {gc['gaia_minus_tess_2x_raw_tcb_deg']:+.1f} -> {gc['gaia_minus_tess_2x_tdb_deg']:+.1f}+/-{gc['gaia_minus_tess_2x_err_deg']:.1f} deg; 10-ep WLS Pdot={gc['wls_10epoch_pdot_s_s']:.2e}+/-{gc['wls_10epoch_pdot_err_s_s']:.2e} (3sig < {gc['wls_10epoch_pdot_3sig_upper_s_s']:.2e} s/s)")
    print(f"   Disclosed 1x phase offset: {gc['gaia_minus_tess_1x_deg']:+.1f}+/-{gc['gaia_minus_tess_1x_err_deg']:.1f} deg ({gc['gaia_minus_tess_1x_tension_sigma']:.2f}sig); BP={gc['gaia_bp_rp_2x_non_detections']['bp']['z_chi2_2dof']:.2f}sig, RP={gc['gaia_bp_rp_2x_non_detections']['rp']['z_chi2_2dof']:.2f}sig")
    print(f"3. 8-Year TESS Pulsar-Style Romer Crucible (4,755 blocks = 642,614 pts):")
    print(f"   EXACT P_Gaia  ({P_GAIA:.5f}d): 1-dof={romer_pgaia['dc_1dof_locked']:.2f} ({romer_pgaia['sigma_1dof_locked']:.2f}sig, p_emp={emp_null['P_gaia_1dof_p_emp']:.4f} [{emp_null['P_gaia_1dof_z_emp']:.2f}sig]), tau={romer_pgaia['tau_1dof_s']:+.2f}+/-{romer_pgaia['tau_1dof_err_s']:.2f}s | PM={romer_pgaia['dc_pm_2dof']:.2f}, AM={romer_pgaia['dc_am_2dof']:.2f}")
    print(f"   JOINT P_joint ({P_JOINT:.5f}d): 1-dof={romer_pjoint['dc_1dof_locked']:.2f} ({romer_pjoint['sigma_1dof_locked']:.2f}sig, p_emp_1t={emp_null['P_joint_1dof_p_emp_single_trial']:.4f}), tau={romer_pjoint['tau_1dof_s']:+.2f}+/-{romer_pjoint['tau_1dof_err_s']:.2f}s | PM={romer_pjoint['dc_pm_2dof']:.2f}, AM={romer_pjoint['dc_am_2dof']:.2f}")
    print(f"   18p Intra-sector only: P_Gaia 1-dof={intra_sector_18p['P_gaia']['dc_1dof_locked_18p']:.2f} ({intra_sector_18p['P_gaia']['sigma_1dof_locked_18p']:.2f}sig, tau={intra_sector_18p['P_gaia']['tau_1dof_18p_s']:+.2f}+/-{intra_sector_18p['P_gaia']['tau_1dof_18p_err_s']:.2f}s, {intra_sector_18p['P_gaia']['n_sectors_positive_out_of_9']}/9 pos) | P_joint={intra_sector_18p['P_joint']['dc_1dof_locked_18p']:.2f} ({intra_sector_18p['P_joint']['sigma_1dof_locked_18p']:.2f}sig, {intra_sector_18p['P_joint']['n_sectors_positive_out_of_9']}/9 pos)")
    print(f"   Eccentric template: e=0.130 1-dof={ecc_romer_checks['gaia_catalog_e0p130']['dc_1dof_ecc']:.2f} (tau={ecc_romer_checks['gaia_catalog_e0p130']['tau_1dof_ecc_s']:.2f}s, r={ecc_romer_checks['gaia_catalog_e0p130']['corr_with_circular']:.4f}) | e=0.196 1-dof={ecc_romer_checks['raw_ccd_best_e0p196']['dc_1dof_ecc']:.2f} (tau={ecc_romer_checks['raw_ccd_best_e0p196']['tau_1dof_ecc_s']:.2f}s)")
    print(f"4. Photometry & Ephemeris: Overlum vs Montreal 0.60 M_sun DA (M_G={MONTREAL_0P6_DA_MG}): +{overlum_da:.2f} mag ({flux_excess_da:.2f}x); Cyc 275 sigma_t=+/-{rv_ephem[1]['ephem_sigma_d']:.2f} d (+/-{rv_ephem[1]['ephem_sigma_deg']:.1f} deg)")
    print(f"Runtime: {results['runtime_sec']:.2f} s | Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
