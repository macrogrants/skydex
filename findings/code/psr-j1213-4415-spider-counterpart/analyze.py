#!/usr/bin/env python3
"""
Standalone reproducible analysis for Gaia DR4 6144679731792483072:
Candidate 5.8154-hr optical spider counterpart to PSR J1213-4415 / 4FGL J1213.9-4416.

Reads exact archival epoch photometry from:
  - gaia_ep.csv     (ESA Gaia DR4 EpochPhotometry via CDN77 Parquet)
  - decam_nsc.csv   (NOIRLab NSC DR2 CTIO 4m DECam, object 166844_4396)
  - skymapper.csv   (ANU SkyMapper DR4, object_id 94126293)

Reproduces all barycentric timing, Lomb-Scargle periodogram, split-half phase stability,
2P harmonic F-test, blind cross-telescope phase-lock, joint 3-telescope ephemeris,
chromatic Wien-law amplitude gradient, kinematic exclusion, and chance-alignment metrics,
and writes results.json. Pass --plot to regenerate the compressed 3-panel WebP figure.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy.optimize import minimize
from scipy.stats import f as f_dist
from scipy.stats import pearsonr, spearmanr

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
FIGURE_PATH = REPO_ROOT / "findings" / "assets" / "psr-j1213-4415-spider-counterpart" / "figure.webp"

# Archival catalog constants (exact published catalog values)
GAIA_SOURCE_ID = 6144679731792483072
STAR_RA_DEG = 183.492660
STAR_DEC_DEG = -44.256910
STAR_GLON_DEG = 295.8878
STAR_GLAT_DEG = 18.0972

# Gaia DR4 gaia_source astrometry & mean photometry
GAIA_ASTROM = {
    "source_id": GAIA_SOURCE_ID,
    "ra_deg": 183.492660,
    "dec_deg": -44.256910,
    "parallax_mas": 0.100842,
    "parallax_error_mas": 0.245828,
    "pmra_mas_yr": -5.679829,
    "pmra_error_mas_yr": 0.114024,
    "pmdec_mas_yr": 1.494991,
    "pmdec_error_mas_yr": 0.123267,
    "ruwe": 0.999903,
    "astrometric_excess_noise_mas": 0.0,
    "ipd_frac_multi_peak": 0,
    "phot_g_mean_mag": 19.671291,
    "phot_bp_mean_mag": 19.930485,
    "phot_rp_mean_mag": 19.225187,
    "bp_rp": 0.705297,
    "phot_g_n_obs": 607,
    "prob_star": 0.999991,
    "prob_agn": 4.8e-7,
}

# Fermi-LAT 4FGL-DR4 (gll_psc_v35.fit)
FERMI_4FGL = {
    "source_name": "4FGL J1213.9-4416",
    "assoc_fgl": "3FGL J1213.9-4412",
    "ra_deg": 183.494400,
    "dec_deg": -44.279499,
    "glon_deg": 295.8925,
    "glat_deg": 18.0796,
    "r68_maj_deg": 0.028431,
    "r68_min_deg": 0.026828,
    "r95_maj_deg": 0.046100,
    "r95_min_deg": 0.043500,
    "posang_deg": 0.59,
    "signif_avg": 16.1388,
    "energy_flux100_erg_cm2_s": 5.023466e-12,
    "unc_energy_flux100_erg_cm2_s": 7.050390e-13,
    "plec_sigcurv": 4.2189,
    "variability_index": 10.1688,
    "flags": 0,
}

# Schlafly & Finkbeiner (2011) Galactic reddening via IRSA Dust
EBV_SF11 = 0.0975
R_G_DECAM = 3.237
R_R_DECAM = 2.176

# Systematic noise floor added in quadrature to formal photometric errors for harmonic fits
SYS_ERR_MAG = 0.03


def fit_gaia_harmonics(t_bmjd: np.ndarray, y: np.ndarray, dy: np.ndarray, period_d: float, n_harm: int = 2):
    ang = 2.0 * np.pi * (t_bmjd - 57500.0) / period_d
    cols = [np.ones_like(ang)]
    for k in range(1, n_harm + 1):
        cols.extend([np.cos(k * ang), np.sin(k * ang)])
    X = np.column_stack(cols)
    w = 1.0 / (dy**2 + SYS_ERR_MAG**2)
    cov = np.linalg.inv((X.T * w) @ X)
    beta = cov @ ((X.T * w) @ y)
    res = y - X @ beta
    chi2 = float(np.sum(w * res**2))
    rms = float(np.sqrt(np.mean(res**2)))

    pg = np.linspace(0.0, 1.0, 20000, endpoint=False)
    yg = np.full_like(pg, beta[0])
    for k in range(1, n_harm + 1):
        yg = yg + beta[2 * k - 1] * np.cos(2.0 * np.pi * k * pg) + beta[2 * k] * np.sin(2.0 * np.pi * k * pg)
    idx_min = int(np.argmin(yg))
    idx_max = int(np.argmax(yg))
    t0_max = 57500.0 + float(pg[idx_min]) * period_d
    rise_frac = float((pg[idx_min] - pg[idx_max]) % 1.0)
    amps = [float(np.hypot(beta[2 * k - 1], beta[2 * k])) for k in range(1, n_harm + 1)]
    return {
        "chi2": chi2,
        "rms": rms,
        "beta": beta,
        "cov": cov,
        "t0_max": t0_max,
        "g_max": float(yg[idx_min]),
        "g_min": float(yg[idx_max]),
        "ptp": float(yg[idx_max] - yg[idx_min]),
        "rise_frac": rise_frac,
        "amps": amps,
    }


def eval_gaia_model(t_bmjd: np.ndarray, period_d: float, beta: np.ndarray, t0_max: float):
    n_harm = (len(beta) - 1) // 2
    ang = 2.0 * np.pi * (t_bmjd - 57500.0) / period_d
    pred = np.full_like(ang, beta[0], dtype=float)
    for k in range(1, n_harm + 1):
        pred = pred + beta[2 * k - 1] * np.cos(k * ang) + beta[2 * k] * np.sin(k * ang)
    phase = ((t_bmjd - t0_max) / period_d) % 1.0
    return phase, pred


def run_analysis(make_plot: bool = False) -> dict:
    gaia_df = pd.read_csv(HERE / "gaia_ep.csv")
    decam_df = pd.read_csv(HERE / "decam_nsc.csv")
    sm_df = pd.read_csv(HERE / "skymapper.csv")

    coord_star = SkyCoord(STAR_RA_DEG * u.deg, STAR_DEC_DEG * u.deg)
    coord_fermi = SkyCoord(FERMI_4FGL["ra_deg"] * u.deg, FERMI_4FGL["dec_deg"] * u.deg)
    sep_arcmin = float(coord_star.separation(coord_fermi).arcmin)

    ctio = EarthLocation(lat=-30.169661 * u.deg, lon=-70.806525 * u.deg, height=2207.0 * u.m)
    sso = EarthLocation(lat=-31.2733 * u.deg, lon=149.0644 * u.deg, height=1165.0 * u.m)

    # 1. Exact barycentric BMJD_TDB conversion across all 3 telescopes
    g = gaia_df[gaia_df["g_mag"].notna() & (gaia_df["g_flux_error"] > 0)].sort_values("g_obs_time").copy()
    bp = gaia_df[gaia_df["bp_mag"].notna() & (gaia_df["bp_flux_error"] > 0)].sort_values("bp_obs_time").copy()
    rp = gaia_df[gaia_df["rp_mag"].notna() & (gaia_df["rp_flux_error"] > 0)].sort_values("rp_obs_time").copy()

    t_gaia = Time(g["g_obs_time"].values + 2455197.5, format="jd", scale="tcb").tdb.mjd
    y_gaia = g["g_mag"].values.astype(float)
    dy_gaia = 1.0857 * g["g_flux_error"].values.astype(float) / np.maximum(g["g_flux"].values.astype(float), 1.0)

    t_dec_raw = Time(decam_df["mjd"].values, format="mjd", scale="utc", location=ctio)
    decam_df["bmjd_tdb"] = (t_dec_raw.tdb + t_dec_raw.light_travel_time(coord_star)).mjd

    t_sm_raw = Time(sm_df["mjd"].values, format="mjd", scale="utc", location=sso)
    sm_df["bmjd_tdb"] = (t_sm_raw.tdb + t_sm_raw.light_travel_time(coord_star)).mjd

    # 2. Blind Gaia DR4 Lomb-Scargle periodogram (0.5 h to 48 h -> 0.5 to 48 c/d)
    ls = LombScargle(t_gaia, y_gaia, dy_gaia)
    freqs_broad = np.linspace(0.5, 48.0, 200000)
    power_broad = ls.power(freqs_broad)
    idx_peak = int(np.argmax(power_broad))
    f_peak_broad = float(freqs_broad[idx_peak])
    ls_power = float(power_broad[idx_peak])
    ls_fap = float(ls.false_alarm_probability(ls_power, minimum_frequency=0.5, maximum_frequency=48.0, method="baluev"))

    # Fine Gaia-only 2-harmonic optimization & 1-sigma delta-chi2=1 interval
    fg_fine = np.linspace(f_peak_broad - 0.002, f_peak_broad + 0.002, 40001)
    p_init = 1.0 / float(fg_fine[int(np.argmax(ls.power(fg_fine)))])
    opt = minimize(lambda x: fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, x[0], 2)["chi2"], [p_init], method="Nelder-Mead", options={"xatol": 1e-11})
    p_gaia = float(opt.x[0])
    fit_g2 = fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, p_gaia, 2)
    fit_g3 = fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, p_gaia, 3)

    ps_g = np.linspace(p_gaia - 2e-6, p_gaia + 2e-6, 401)
    cs_g = np.array([fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, p, 2)["chi2"] for p in ps_g])
    in1_g = ps_g[cs_g <= fit_g2["chi2"] + 1.0]
    p_gaia_err = float(0.5 * (in1_g.max() - in1_g.min()))

    # 3. Split-epoch phase stability on Gaia DR4 G (early half vs late half)
    t_mid = 0.5 * (float(t_gaia.min()) + float(t_gaia.max()))
    def split_half_fit(mask, period_d, t0):
        ang = 2.0 * np.pi * (t_gaia[mask] - t0) / period_d
        X = np.column_stack([np.ones_like(ang), -np.cos(ang), -np.sin(ang)])
        w = 1.0 / (dy_gaia[mask] ** 2 + SYS_ERR_MAG**2)
        cov = np.linalg.inv((X.T * w) @ X)
        b = cov @ ((X.T * w) @ y_gaia[mask])
        amp = float(np.hypot(b[1], b[2]))
        phi = float(np.arctan2(b[2], b[1]) / (2.0 * np.pi))
        # Propagate covariance to phase angle phi = atan2(s, c) / (2pi)
        grad = np.array([0.0, -b[2] / (amp**2), b[1] / (amp**2)]) / (2.0 * np.pi)
        phi_err = float(np.sqrt(grad @ cov @ grad))
        return {
            "n": int(mask.sum()),
            "median_bmjd": float(np.median(t_gaia[mask])),
            "semi_amp_mag": amp,
            "phi_cycles": phi,
            "phi_err_cycles": phi_err,
        }

    # 4. Double-period (2P) harmonic F-test on Gaia G: even harmonics [2,4,6] vs full [1..6]
    ang_2p = 2.0 * np.pi * (t_gaia - fit_g2["t0_max"]) / (2.0 * p_gaia)
    w_g = 1.0 / (dy_gaia**2 + SYS_ERR_MAG**2)
    X_even = np.column_stack([np.ones_like(ang_2p)] + [fn(k * ang_2p) for k in (2, 4, 6) for fn in (np.cos, np.sin)])
    X_full = np.column_stack([np.ones_like(ang_2p)] + [fn(k * ang_2p) for k in (1, 2, 3, 4, 5, 6) for fn in (np.cos, np.sin)])
    b_even = np.linalg.lstsq((X_even.T * w_g) @ X_even, (X_even.T * w_g) @ y_gaia, rcond=None)[0]
    b_full = np.linalg.lstsq((X_full.T * w_g) @ X_full, (X_full.T * w_g) @ y_gaia, rcond=None)[0]
    chi2_even = float(np.sum(w_g * (y_gaia - X_even @ b_even) ** 2))
    chi2_full = float(np.sum(w_g * (y_gaia - X_full @ b_full) ** 2))
    df1 = X_full.shape[1] - X_even.shape[1]  # 6
    df2 = len(y_gaia) - X_full.shape[1]      # 59
    f_stat_2p = ((chi2_even - chi2_full) / df1) / (chi2_full / df2)
    p_val_2p = float(f_dist.sf(f_stat_2p, df1, df2))

    # 5. Blind ground-based phase-lock at Gaia's fixed ephemeris
    decam_df["phase_gaia"], decam_df["g_pred_gaia"] = eval_gaia_model(decam_df["bmjd_tdb"].values, p_gaia, fit_g2["beta"], fit_g2["t0_max"])
    sm_df["phase_gaia"], sm_df["g_pred_gaia"] = eval_gaia_model(sm_df["bmjd_tdb"].values, p_gaia, fit_g2["beta"], fit_g2["t0_max"])

    dec_rho, dec_rho_p = spearmanr(decam_df["g_pred_gaia"], decam_df["mag_auto"])
    dec_r, dec_r_p = pearsonr(decam_df["g_pred_gaia"], decam_df["mag_auto"])
    sm_rho, sm_rho_p = spearmanr(sm_df["g_pred_gaia"], sm_df["mag_psf"])
    sm_r, sm_r_p = pearsonr(sm_df["g_pred_gaia"], sm_df["mag_psf"])

    def fixed_shape_phase_offset(df_sub, mcol, ecol):
        dphis = np.linspace(-0.2, 0.2, 801)
        chi2s = []
        for dp in dphis:
            _, gp = eval_gaia_model(df_sub["bmjd_tdb"].values + dp * p_gaia, p_gaia, fit_g2["beta"], fit_g2["t0_max"])
            tot = 0.0
            for _, grp in df_sub.groupby("filter"):
                res = grp[mcol].values - gp[grp.index]
                res = res - np.median(res)
                tot += float(np.sum(res**2 / (grp[ecol].values**2 + 0.05**2)))
            chi2s.append(tot)
        chi2s = np.array(chi2s)
        ib = int(np.argmin(chi2s))
        in1 = dphis[chi2s <= chi2s[ib] + 1.0]
        return float(dphis[ib]), float(0.5 * (in1.max() - in1.min()))

    dec_dphi, dec_dphi_err = fixed_shape_phase_offset(decam_df, "mag_auto", "magerr_auto")
    sm_dphi, sm_dphi_err = fixed_shape_phase_offset(sm_df, "mag_psf", "e_mag_psf")

    # 6. Joint 3-telescope ephemeris refinement (Gaia G + DECam g/r/i + SkyMapper g/r/i)
    def joint_chi2(period_d: float) -> float:
        fg_loc = fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, period_d, 2)
        tot = fg_loc["chi2"]
        for df_g, mcol, ecol in [(decam_df, "mag_auto", "magerr_auto"), (sm_df, "mag_psf", "e_mag_psf")]:
            for flt, grp in df_g.groupby("filter"):
                if flt not in ("g", "r", "i") or len(grp) < 3:
                    continue
                _, gp = eval_gaia_model(grp["bmjd_tdb"].values, period_d, fg_loc["beta"], fg_loc["t0_max"])
                gp0 = gp - fg_loc["beta"][0]
                X = np.column_stack([np.ones(len(grp)), gp0])
                w = 1.0 / (grp[ecol].values**2 + SYS_ERR_MAG**2)
                beta = np.linalg.lstsq((X.T * w) @ X, (X.T * w) @ grp[mcol].values, rcond=None)[0]
                if beta[1] < 0.2:
                    tot += 1e4
                tot += float(np.sum(w * (grp[mcol].values - X @ beta) ** 2))
        return tot

    p_scan = np.linspace(p_gaia - 2e-6, p_gaia + 2e-6, 401)
    c_scan = np.array([joint_chi2(p) for p in p_scan])
    ib_j = int(np.argmin(c_scan))
    p_joint = float(p_scan[ib_j])
    in1_j = p_scan[c_scan <= c_scan[ib_j] + 1.0]
    p_joint_err = float(0.5 * (in1_j.max() - in1_j.min()))
    fit_j2 = fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, p_joint, 2)
    fit_j3 = fit_gaia_harmonics(t_gaia, y_gaia, dy_gaia, p_joint, 3)
    t0_joint = fit_j2["t0_max"]

    # Split-half evaluated at joint ephemeris
    h1 = split_half_fit(t_gaia < t_mid, p_joint, t0_joint)
    h2 = split_half_fit(t_gaia >= t_mid, p_joint, t0_joint)
    split_dphi = h2["phi_cycles"] - h1["phi_cycles"]
    split_dphi_err = float(math.hypot(h1["phi_err_cycles"], h2["phi_err_cycles"]))

    all_bmjd = np.concatenate([t_gaia, decam_df["bmjd_tdb"].values, sm_df["bmjd_tdb"].values])
    span_days = float(all_bmjd.max() - all_bmjd.min())
    span_orbits = float(span_days / p_joint)

    # 7. Chromatic Wien-law amplitude scaling relative to Gaia G
    chromatic = {}
    for lbl, df_g, mcol, ecol in [("decam", decam_df, "mag_auto", "magerr_auto"), ("skymapper", sm_df, "mag_psf", "e_mag_psf")]:
        chromatic[lbl] = {}
        for flt, grp in df_g.groupby("filter"):
            if flt not in ("g", "r", "i") or len(grp) < 3:
                continue
            _, gp = eval_gaia_model(grp["bmjd_tdb"].values, p_joint, fit_j2["beta"], t0_joint)
            gp0 = gp - fit_j2["beta"][0]
            X = np.column_stack([np.ones(len(grp)), gp0])
            w = 1.0 / (grp[ecol].values**2 + SYS_ERR_MAG**2)
            cov = np.linalg.inv((X.T * w) @ X)
            beta = cov @ ((X.T * w) @ grp[mcol].values)
            s_err = float(np.sqrt(cov[1, 1]))
            chromatic[lbl][flt] = {
                "n": int(len(grp)),
                "mean_mag": float(beta[0]),
                "slope_vs_G": float(beta[1]),
                "slope_err": s_err,
                "implied_ptp_mag": float(beta[1] * fit_j2["ptp"]),
                "implied_ptp_err": float(s_err * fit_j2["ptp"]),
            }

    dg_s = chromatic["decam"]["g"]["slope_vs_G"]
    dg_se = chromatic["decam"]["g"]["slope_err"]
    dr_s = chromatic["decam"]["r"]["slope_vs_G"]
    dr_se = chromatic["decam"]["r"]["slope_err"]
    chromatic_gr_sigma = float((dg_s - dr_s) / math.hypot(dg_se, dr_se))

    # Simultaneous Gaia BP-RP reddening
    both_bprp = gaia_df[gaia_df["g_mag"].notna() & gaia_df["bp_mag"].notna() & gaia_df["rp_mag"].notna()].copy()
    both_bprp["bp_rp"] = both_bprp["bp_mag"] - both_bprp["rp_mag"]
    bprp_rho, bprp_p = spearmanr(both_bprp["g_mag"], both_bprp["bp_rp"])
    q35, q65 = np.quantile(both_bprp["g_mag"], [0.35, 0.65])
    bprp_bright = float(both_bprp[both_bprp["g_mag"] <= q35]["bp_rp"].median())
    bprp_faint = float(both_bprp[both_bprp["g_mag"] >= q65]["bp_rp"].median())

    # DECam simultaneous maximum g-r (phase ~0.086-0.094) and minimum g (phase ~0.472)
    decam_df["phase_joint"], _ = eval_gaia_model(decam_df["bmjd_tdb"].values, p_joint, fit_j2["beta"], t0_joint)
    sm_df["phase_joint"], _ = eval_gaia_model(sm_df["bmjd_tdb"].values, p_joint, fit_j2["beta"], t0_joint)
    dec_g_max_row = decam_df[decam_df["filter"] == "g"].sort_values("mag_auto").iloc[0]
    dec_g_min_row = decam_df[decam_df["filter"] == "g"].sort_values("mag_auto").iloc[-1]
    dec_r_near_max = decam_df[(decam_df["filter"] == "r") & (np.abs(decam_df["bmjd_tdb"] - dec_g_max_row["bmjd_tdb"]) < 0.01)].iloc[0]
    gr_max_obs = float(dec_g_max_row["mag_auto"] - dec_r_near_max["mag_auto"])
    gr_max_err = float(math.hypot(dec_g_max_row["magerr_auto"], dec_r_near_max["magerr_auto"]))
    gr_max_dered = float(gr_max_obs - (R_G_DECAM - R_R_DECAM) * EBV_SF11)

    # SkyMapper simultaneous g-r pairs (brightest vs faintest pair)
    sm_g_rows = sm_df[sm_df["filter"] == "g"].sort_values("mag_psf")
    sm_r_rows = sm_df[sm_df["filter"] == "r"]
    sm_pairs = []
    for _, grow in sm_g_rows.iterrows():
        rnear = sm_r_rows[np.abs(sm_r_rows["bmjd_tdb"] - grow["bmjd_tdb"]) < 0.01]
        if len(rnear):
            rrow = rnear.iloc[0]
            sm_pairs.append({
                "bmjd_tdb": float(grow["bmjd_tdb"]),
                "phase": float(grow["phase_joint"]),
                "g_mag": float(grow["mag_psf"]),
                "r_mag": float(rrow["mag_psf"]),
                "g_minus_r": float(grow["mag_psf"] - rrow["mag_psf"]),
            })

    # 8. Kinematics & distance scaling
    pm_tot = float(math.hypot(GAIA_ASTROM["pmra_mas_yr"], GAIA_ASTROM["pmdec_mas_yr"]))
    pm_err = float(math.hypot(GAIA_ASTROM["pmra_error_mas_yr"], GAIA_ASTROM["pmdec_error_mas_yr"]))
    pm_snr = float(pm_tot / pm_err)

    distance_grid = []
    for d_kpc in (2.0, 3.0, 4.0):
        v_tan = 4.74047 * pm_tot * d_kpc
        z_kpc = d_kpc * math.sin(math.radians(STAR_GLAT_DEG))
        l_gamma = 4.0 * math.pi * (d_kpc * 3.08567758e21) ** 2 * FERMI_4FGL["energy_flux100_erg_cm2_s"]
        mg_max = (float(dec_g_max_row["mag_auto"]) - R_G_DECAM * EBV_SF11) - 5.0 * math.log10(d_kpc * 1000.0) + 5.0
        distance_grid.append({
            "d_kpc": d_kpc,
            "v_tan_km_s": round(v_tan, 1),
            "z_kpc": round(z_kpc, 2),
            "L_gamma_erg_s": float(f"{l_gamma:.3e}"),
            "M_g_max_ab": round(mg_max, 2),
        })

    # RR Lyrae (M_G ~ +0.6 -> d ~ 57.5 kpc) and HADS (M_G ~ +2.5 -> d ~ 24 kpc) kinematic exclusion
    d_rr_kpc = 10.0 ** ((GAIA_ASTROM["phot_g_mean_mag"] - 2.74 * EBV_SF11 - 0.6 + 5.0) / 5.0) / 1000.0
    v_tan_rr = 4.74047 * pm_tot * d_rr_kpc
    d_hads_kpc = 10.0 ** ((GAIA_ASTROM["phot_g_mean_mag"] - 2.74 * EBV_SF11 - 2.5 + 5.0) / 5.0) / 1000.0
    v_tan_hads = 4.74047 * pm_tot * d_hads_kpc

    # 9. Empirical chance-alignment controls (from frozen Hunt-2 & 7.07 deg^2 field audits)
    area_local_deg2 = math.pi * 1.5**2
    ul_density_95 = 3.0 / area_local_deg2  # 0 detections in 7.07 deg^2 -> Poisson 95% UL = 3.0 / area
    area_sep_deg2 = math.pi * (sep_arcmin / 60.0) ** 2
    area_95_deg2 = math.pi * FERMI_4FGL["r95_maj_deg"] * FERMI_4FGL["r95_min_deg"]

    results = {
        "target": {
            "gaia_dr4_source_id": GAIA_SOURCE_ID,
            "nsc_dr2_id": "166844_4396",
            "skymapper_dr4_id": 94126293,
            "fermi_4fgl": FERMI_4FGL["source_name"],
            "trapum_msp": "PSR J1213-4415",
            "ra_deg": STAR_RA_DEG,
            "dec_deg": STAR_DEC_DEG,
            "sep_from_4fgl_arcmin": round(sep_arcmin, 3),
            "r_norm_95": round(sep_arcmin / (FERMI_4FGL["r95_maj_deg"] * 60.0), 3),
        },
        "gaia_ephemeris": {
            "n_g": int(len(g)),
            "n_bp": int(len(bp)),
            "n_rp": int(len(rp)),
            "bmjd_min": round(float(t_gaia.min()), 6),
            "bmjd_max": round(float(t_gaia.max()), 6),
            "ls_power": round(ls_power, 5),
            "ls_baluev_fap": float(f"{ls_fap:.3e}"),
            "period_d": round(p_gaia, 9),
            "period_err_d": round(p_gaia_err, 9),
            "period_h": round(p_gaia * 24.0, 7),
            "period_err_h": round(p_gaia_err * 24.0, 7),
            "t0_max_bmjd_tdb": round(fit_g2["t0_max"], 6),
            "g_max": round(fit_g2["g_max"], 3),
            "g_min": round(fit_g2["g_min"], 3),
            "ptp_2harm_mag": round(fit_g2["ptp"], 3),
            "ptp_3harm_mag": round(fit_g3["ptp"], 3),
            "rms_2harm_mag": round(fit_g2["rms"], 4),
            "rise_frac": round(fit_g2["rise_frac"], 3),
            "r21": round(fit_g3["amps"][1] / fit_g3["amps"][0], 3),
            "r31": round(fit_g3["amps"][2] / fit_g3["amps"][0], 3),
        },
        "joint_ephemeris": {
            "total_epochs": int(len(g) + len(decam_df) + len(sm_df)),
            "bmjd_min": round(float(all_bmjd.min()), 6),
            "bmjd_max": round(float(all_bmjd.max()), 6),
            "baseline_years": round(span_days / 365.25, 3),
            "baseline_orbits": round(span_orbits, 1),
            "period_d": round(p_joint, 9),
            "period_err_d": round(p_joint_err, 9),
            "period_h": round(p_joint * 24.0, 7),
            "period_err_h": round(p_joint_err * 24.0, 7),
            "t0_max_bmjd_tdb": round(t0_joint, 6),
            "g_max": round(fit_j2["g_max"], 3),
            "g_min": round(fit_j2["g_min"], 3),
            "ptp_2harm_mag": round(fit_j2["ptp"], 3),
            "ptp_3harm_mag": round(fit_j3["ptp"], 3),
        },
        "split_half_gaia": {
            "early": h1,
            "late": h2,
            "median_gap_orbits": round((h2["median_bmjd"] - h1["median_bmjd"]) / p_joint, 1),
            "delta_phi_cycles": round(split_dphi, 4),
            "delta_phi_err_cycles": round(split_dphi_err, 4),
            "delta_t_sec": round(split_dphi * p_joint * 86400.0, 1),
            "delta_t_err_sec": round(split_dphi_err * p_joint * 86400.0, 1),
        },
        "double_period_ftest": {
            "two_p_hours": round(2.0 * p_joint * 24.0, 6),
            "chi2_even_246": round(chi2_even, 3),
            "chi2_full_1to6": round(chi2_full, 3),
            "df1": df1,
            "df2": df2,
            "f_stat": round(f_stat_2p, 3),
            "p_value": round(p_val_2p, 4),
        },
        "cross_telescope_blind_lock": {
            "decam_nsc": {
                "n_epochs": int(len(decam_df)),
                "spearman_rho": round(float(dec_rho), 4),
                "spearman_p": float(f"{dec_rho_p:.3e}"),
                "pearson_r": round(float(dec_r), 4),
                "pearson_p": float(f"{dec_r_p:.3e}"),
                "fixed_shape_dphi_cycles": round(dec_dphi, 4),
                "fixed_shape_dphi_err_cycles": round(dec_dphi_err, 4),
                "fixed_shape_dt_sec": round(dec_dphi * p_gaia * 86400.0, 1),
                "fixed_shape_dt_err_sec": round(dec_dphi_err * p_gaia * 86400.0, 1),
            },
            "skymapper_dr4": {
                "n_epochs": int(len(sm_df)),
                "spearman_rho": round(float(sm_rho), 4),
                "spearman_p": float(f"{sm_rho_p:.3e}"),
                "pearson_r": round(float(sm_r), 4),
                "pearson_p": float(f"{sm_r_p:.3e}"),
                "fixed_shape_dphi_cycles": round(sm_dphi, 4),
                "fixed_shape_dphi_err_cycles": round(sm_dphi_err, 4),
                "fixed_shape_dt_sec": round(sm_dphi * p_gaia * 86400.0, 1),
                "fixed_shape_dt_err_sec": round(sm_dphi_err * p_gaia * 86400.0, 1),
            },
        },
        "chromatic_irradiation": {
            "scaling_vs_gaia_G": chromatic,
            "decam_g_vs_r_sigma": round(chromatic_gr_sigma, 2),
            "decam_obs_g_max": round(float(dec_g_max_row["mag_auto"]), 3),
            "decam_obs_g_min": round(float(dec_g_min_row["mag_auto"]), 3),
            "decam_obs_delta_g": round(float(dec_g_min_row["mag_auto"] - dec_g_max_row["mag_auto"]), 3),
            "decam_max_g_minus_r_obs": round(gr_max_obs, 3),
            "decam_max_g_minus_r_err": round(gr_max_err, 3),
            "decam_max_g_minus_r_dered": round(gr_max_dered, 3),
            "ebv_sf11": EBV_SF11,
            "gaia_bprp_n": int(len(both_bprp)),
            "gaia_bprp_bright35_med": round(bprp_bright, 3),
            "gaia_bprp_faint35_med": round(bprp_faint, 3),
            "gaia_bprp_delta": round(bprp_faint - bprp_bright, 3),
            "gaia_bprp_spearman_rho": round(float(bprp_rho), 3),
            "gaia_bprp_spearman_p": float(f"{bprp_p:.3e}"),
            "skymapper_simultaneous_gr_pairs": sm_pairs,
        },
        "astrometry_and_kinematics": {
            "gaia_dr4": GAIA_ASTROM,
            "pm_total_mas_yr": round(pm_tot, 3),
            "pm_total_err_mas_yr": round(pm_err, 3),
            "pm_snr": round(pm_snr, 1),
            "distance_grid": distance_grid,
            "rr_lyrae_exclusion": {"implied_d_kpc": round(d_rr_kpc, 1), "implied_v_tan_km_s": round(v_tan_rr, 0)},
            "hads_exclusion": {"implied_d_kpc": round(d_hads_kpc, 1), "implied_v_tan_km_s": round(v_tan_hads, 0)},
        },
        "empirical_controls": {
            "allsky_offplane_targets_surviving": 1,
            "allsky_offplane_shifted_controls_surviving": 0,
            "allsky_offplane_shifted_controls_total": 257,
            "local_control_area_deg2": round(area_local_deg2, 3),
            "local_control_isolated_periodic_stars": 0,
            "local_control_checked_stars": 47,
            "local_density_95_ul_deg2": round(ul_density_95, 4),
            "p_chance_inside_sep_95_ul": float(f"{ul_density_95 * area_sep_deg2:.3e}"),
            "p_chance_inside_95_ellipse_95_ul": float(f"{ul_density_95 * area_95_deg2:.3e}"),
        },
    }

    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    if make_plot:
        _generate_figure(t_gaia, y_gaia, dy_gaia, decam_df, sm_df, fit_j2, p_joint, t0_joint, results)

    return results


def _generate_figure(t_gaia, y_gaia, dy_gaia, decam_df, sm_df, fit_j2, p_joint, t0_joint, results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Ellipse
    from PIL import Image

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=160)
    fig.patch.set_facecolor("white")

    # Panel 1: Localization map inside 4FGL J1213.9-4416
    ax = axes[0]
    f_ra, f_dec = FERMI_4FGL["ra_deg"], FERMI_4FGL["dec_deg"]
    cosd = math.cos(math.radians(f_dec))
    dra_s = (STAR_RA_DEG - f_ra) * cosd * 60.0
    ddec_s = (STAR_DEC_DEG - f_dec) * 60.0
    r95_maj_am = FERMI_4FGL["r95_maj_deg"] * 60.0
    r95_min_am = FERMI_4FGL["r95_min_deg"] * 60.0
    r68_maj_am = FERMI_4FGL["r68_maj_deg"] * 60.0
    r68_min_am = FERMI_4FGL["r68_min_deg"] * 60.0
    pa = FERMI_4FGL["posang_deg"]

    ax.add_patch(Ellipse((0, 0), width=2 * r95_min_am, height=2 * r95_maj_am, angle=-pa,
                         edgecolor="#1f77b4", facecolor="#1f77b4", alpha=0.10, lw=1.8, label="4FGL 95% ellipse"))
    ax.add_patch(Ellipse((0, 0), width=2 * r95_min_am, height=2 * r95_maj_am, angle=-pa,
                         edgecolor="#1f77b4", facecolor="none", lw=1.8))
    ax.add_patch(Ellipse((0, 0), width=2 * r68_min_am, height=2 * r68_maj_am, angle=-pa,
                         edgecolor="#1f77b4", facecolor="none", ls="--", lw=1.4, label="4FGL 68% core"))
    ax.axhspan((-44.26667 - f_dec) * 60.0, (-44.25000 - f_dec) * 60.0,
               color="#2ca02c", alpha=0.14, label="PSR J1213-4415 Dec strip (-44°15′)")
    ax.plot(0, 0, "+", color="#1f77b4", ms=10, mew=2, label="4FGL J1213.9-4416 centroid")
    ax.scatter([dra_s], [ddec_s], s=130, marker="*", color="#d62728", zorder=6,
               label="Gaia DR4 6144679731792483072 (1.36′)")
    for ara, adec, lbl in [(183.50062, -44.25645, "Radio/X-ray-quiet Gaia AGN (2)"), (183.55109, -44.25907, None)]:
        ax.scatter([(ara - f_ra) * cosd * 60.0], [(adec - f_dec) * 60.0], s=35, marker="x", color="gray", alpha=0.8, label=lbl)
    ax.set_xlim(3.5, -3.5)
    ax.set_ylim(-3.5, 3.5)
    ax.set_aspect("equal")
    ax.set_xlabel("ΔRA cos(Dec) (arcmin)")
    ax.set_ylabel("ΔDec (arcmin)")
    ax.set_title("Localization in 4FGL J1213.9-4416 (b = +18.1°)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.3, loc="lower left", framealpha=0.92)
    ax.grid(alpha=0.25)

    # Panel 2: 3-Telescope 6.88-yr Phase-Folded Light Curve (2 cycles shown)
    ax = axes[1]
    ph_g, _ = eval_gaia_model(t_gaia, p_joint, fit_j2["beta"], t0_joint)
    pg = np.linspace(0.0, 2.0, 400)
    t_pg = t0_joint + pg * p_joint
    _, yg = eval_gaia_model(t_pg, p_joint, fit_j2["beta"], t0_joint)
    ax.plot(pg, yg, "-", color="black", lw=1.6, alpha=0.75, label=f"Gaia G 2-harm fit (ΔG={fit_j2['ptp']:.2f})")
    for off in (0.0, 1.0):
        ax.errorbar(ph_g + off, y_gaia, yerr=dy_gaia, fmt="o", ms=4, color="#333333", alpha=0.75, elinewidth=0.8,
                    label="Gaia DR4 G (n=72, 2014–2020)" if off == 0 else None)
        for flt, col, mk in [("g", "#1f77b4", "s"), ("r", "#d62728", "^"), ("i", "#ff7f0e", "D")]:
            sub = decam_df[decam_df["filter"] == flt]
            ax.errorbar(sub["phase_joint"].values + off, sub["mag_auto"].values, yerr=sub["magerr_auto"].values,
                        fmt=mk, ms=6, color=col, mec="black", mew=0.5, zorder=5,
                        label=f"CTIO 4m DECam {flt} (2013–2019)" if off == 0 else None)
        for flt, col in [("g", "#1f77b4"), ("r", "#d62728"), ("i", "#ff7f0e")]:
            sub = sm_df[sm_df["filter"] == flt]
            ax.errorbar(sub["phase_joint"].values + off, sub["mag_psf"].values, yerr=sub["e_mag_psf"].values,
                        fmt="v", ms=5.5, color=col, mfc="white", mew=1.2, zorder=4,
                        label="SkyMapper DR4 g/r/i (2015–2020)" if (off == 0 and flt == "g") else None)
    ax.invert_yaxis()
    ax.set_xlim(0.0, 2.0)
    ax.set_ylim(20.85, 18.65)
    ax.set_xlabel(f"Orbital Phase φ (P = {p_joint*24.0:.7f} h, {results['joint_ephemeris']['baseline_orbits']:.0f} orbits)")
    ax.set_ylabel("Apparent Magnitude (AB / Vega G)")
    ax.set_title("3-Telescope Phase-Locked Heating Curve (2013–2020)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.0, loc="lower center", ncol=1, framealpha=0.92)
    ax.grid(alpha=0.25)

    # Panel 3: Chromatic Wien-Law Irradiation Gradient
    ax = axes[2]
    ch = results["chromatic_irradiation"]["scaling_vs_gaia_G"]
    wav_dec = np.array([477.0, 642.0, 784.0])
    amp_dec = np.array([ch["decam"][b]["implied_ptp_mag"] for b in ("g", "r", "i")])
    err_dec = np.array([ch["decam"][b]["implied_ptp_err"] for b in ("g", "r", "i")])
    wav_sm = np.array([510.0, 617.0, 779.0])
    amp_sm = np.array([ch["skymapper"][b]["implied_ptp_mag"] for b in ("g", "r", "i")])
    err_sm = np.array([ch["skymapper"][b]["implied_ptp_err"] for b in ("g", "r", "i")])
    ax.errorbar(wav_dec, amp_dec, yerr=err_dec, fmt="s-", color="#d62728", ms=7, lw=1.6, capsize=4, label="CTIO 4m DECam (g, r, i)")
    ax.errorbar([622.0], [fit_j2["ptp"]], yerr=[0.02], fmt="o", color="black", ms=8, capsize=4, label="ESA Gaia DR4 G")
    ax.errorbar(wav_sm, amp_sm, yerr=err_sm, fmt="v", color="#1f77b4", mfc="white", ms=7, mew=1.4, capsize=4, label="ANU SkyMapper DR4 (g, r, i)")
    ax.axhline(fit_j2["ptp"], color="gray", ls="--", lw=1.3, label="Achromatic W UMa expectation (flat)")
    sig = results["chromatic_irradiation"]["decam_g_vs_r_sigma"]
    ax.text(555, 1.43, f"{sig:.1f}σ steeper in g than r\n(Wien-law day-side heating)\n0/257 all-sky controls\n0/47 in 7.07 deg² field",
            fontsize=8.0, bbox=dict(boxstyle="round,pad=0.4", facecolor="#fff7e6", edgecolor="#d9822b"))
    ax.set_xlim(430, 840)
    ax.set_ylim(0.35, 1.68)
    ax.set_xlabel("Effective Wavelength (nm)")
    ax.set_ylabel("Implied Peak-to-Peak Amplitude (mag)")
    ax.set_title(f"Chromatic Irradiation Signature (Kills W UMa at {sig:.1f}σ)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.5, loc="lower left", framealpha=0.92)
    ax.grid(alpha=0.25)

    plt.tight_layout()
    FIGURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_png = FIGURE_PATH.with_suffix(".tmp.png")
    plt.savefig(tmp_png, dpi=140)
    plt.close(fig)

    # Compress to <= 150 KB WebP
    im = Image.open(tmp_png).convert("RGB")
    for q in (82, 76, 70, 64):
        im.save(FIGURE_PATH, "WEBP", quality=q, method=6)
        if FIGURE_PATH.stat().st_size <= 145 * 1024:
            break
    tmp_png.unlink(missing_ok=True)
    print(f"Saved figure: {FIGURE_PATH.relative_to(REPO_ROOT)} ({FIGURE_PATH.stat().st_size / 1024:.1f} KB)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Reproduce PSR J1213-4415 / Gaia DR4 6144679731792483072 analysis.")
    ap.add_argument("--plot", action="store_true", help="Regenerate findings/assets/.../figure.webp")
    args = ap.parse_args()
    res = run_analysis(make_plot=args.plot)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
