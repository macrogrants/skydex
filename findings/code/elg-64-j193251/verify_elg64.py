#!/usr/bin/env python3
"""
ELG-64 (2MASS J19325118+0817564 / Gaia DR4 4296045268408315264 / TIC 27713430):
Standalone Pure-NumPy Offline Verification Script (runs under `python3 -I`).

Reproduces from frozen public archive data (`data_bundle.json`):
  1. Full 75-transit Gaia DR4 EpochPhotometry analysis (18-transit >=157-day super-eclipse
     reaching >=1.213 mag [>=67.3% flux blocked], two-tiered ingress shelf + steep core plunge,
     and 53-transit post-eclipse baseline MAD = 2.7 mmag).
  2. Three independent achromaticity estimators (zero-intercept OLS, free-intercept OLS, and
     5,000-trial bootstrap) on d(BP-RP)/dG and dBP/dRP, quantifying rejection of fine/ISM and
     1-micron silicate dust models.
  3. Bare mature F5V photosphere SED verification (PS1 + Gaia + 2MASS + AllWISE vs gaiadr4.ap_xp),
     Galactic height z = -251 pc, H-alpha non-emission, and Gaia DR4 SEA/IPD isolation audit.
  4. Combined 15.4-year (2,190-epoch) PS1 DR2 + Gaia DR4 + ZTF DR23 baseline & exact period
     exclusion (P > 10.1 yr, aside from a 0.01 yr sliver at 9.15 yr).
  5. First-principles sharp-edge velocity, AU-scale occulter diameter, and Hill-sphere mass bounds.

Optional `--make-plate` flag regenerates the 4-panel figure (`figure.webp`) and annotated
Pan-STARRS1 cutout (`cutout.webp`) if `matplotlib` and `Pillow` are available.
"""
import argparse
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


def bootstrap_origin(x, y, n_boot=5000, seed=42):
    rng = np.random.default_rng(seed)
    n = len(x)
    idx = rng.integers(0, n, size=(n_boot, n))
    xb = x[idx]
    yb = y[idx]
    sb = np.sum(xb * yb, axis=1) / np.sum(xb * xb, axis=1)
    return float(np.median(sb)), float(np.percentile(sb, 2.5)), float(np.percentile(sb, 97.5)), float(np.std(sb))


def verify(bundle):
    # 1. Unpack Gaia DR4 75 transits
    arr = bundle["gaia_dr4_epoch_phot"]
    t = np.array([r[0] for r in arr], dtype=float)
    g = np.array([r[1] for r in arr], dtype=float)
    ge = np.array([r[2] for r in arr], dtype=float)
    bp = np.array([np.nan if r[3] is None else float(r[3]) for r in arr], dtype=float)
    rp = np.array([np.nan if r[4] is None else float(r[4]) for r in arr], dtype=float)
    yr = 2010.0 + t / 365.25
    mjd_g = t + 2455197.5 - 2400000.5

    # Post-eclipse baseline (t > 1950 -> 2015.34 to 2020.00)
    post = t > 1950.0
    g0 = float(np.median(g[post]))
    bp0 = float(np.nanmedian(bp[post]))
    rp0 = float(np.nanmedian(rp[post]))
    dg = g - g0
    dbp = bp - bp0
    drp = rp - rp0
    dcol = dbp - drp

    mad_g_post = float(1.4826 * np.median(np.abs(dg[post])))
    std_g_post = float(np.std(dg[post]))
    ok_col_post = post & np.isfinite(dcol)
    mad_col_post = float(1.4826 * np.median(np.abs(dcol[ok_col_post])))
    post_outliers_gt002_1sig = int(np.sum(post & (np.abs(dg) > 0.02) & (np.abs(dg) > ge)))

    # Eclipse transits (t < 1890, dG > 0.05)
    ecl = (t < 1890.0) & (dg > 0.05)
    ecl_sim = ecl & np.isfinite(dcol)
    deep_sim = ecl_sim & (dg > 0.70)
    recov_idx = int(np.where(t > 1890.0)[0][0])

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

    # 2. Achromaticity & dust-rejection tests (3 independent estimators)
    s_all, se_all = ols_origin(dg[ecl_sim], dcol[ecl_sim])
    sf_all, sef_all, cf_all, secf_all = ols_free(dg[ecl_sim], dcol[ecl_sim])
    sb_med, sb_lo, sb_hi, sb_std = bootstrap_origin(dg[ecl_sim], dcol[ecl_sim])

    r_all, re_all = ols_origin(drp[ecl_sim], dbp[ecl_sim])
    rb_med, rb_lo, rb_hi, rb_std = bootstrap_origin(drp[ecl_sim], dbp[ecl_sim])

    s_deep, se_deep = ols_origin(dg[deep_sim], dcol[deep_sim])
    r_deep, re_deep = ols_origin(drp[deep_sim], dbp[deep_sim])

    sig_vs_ism_col = (0.48 - s_all) / se_all
    sig_vs_1um_col = (0.25 - s_all) / se_all
    sig_vs_ism_ratio = (1.85 - r_all) / re_all
    sig_vs_1um_ratio = (1.38 - r_all) / re_all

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

    # 4. Combined 15.4-year PS1 + Gaia + ZTF baseline & exact period exclusion
    base_mjds = []
    ps1_stats = {}
    n_ps1_tot = 0
    for b, pts in bundle["ps1_dr2_epochs"].items():
        n_ps1_tot += len(pts)
        mags = np.array([p[1] for p in pts])
        mjds = np.array([p[0] for p in pts])
        med = float(np.median(mags))
        mad = float(1.4826 * np.median(np.abs(mags - med)))
        ps1_stats[b] = {"n": len(pts), "med": round(med, 3), "mad": round(mad, 4)}
        for mjd, mg, _ in pts:
            if abs(mg - med) < 0.08:
                base_mjds.append(mjd)

    for mjd_i, tg_i in zip(mjd_g, t):
        if tg_i > 1895.0:
            base_mjds.append(float(mjd_i))

    ztf_stats = {}
    n_ztf_tot = 0
    for b, pts in bundle["ztf_dr23_epochs"].items():
        n_ztf_tot += len(pts)
        mags = np.array([p[1] for p in pts])
        mjds = np.array([p[0] for p in pts])
        med = float(np.median(mags))
        mad = float(1.4826 * np.median(np.abs(mags - med)))
        n_faint = int(np.sum((mags - med) > 0.15))
        bins = {}
        for mjd_i, mg_i, _ in pts:
            bins.setdefault(int((mjd_i - mjds[0]) // 30), []).append(mg_i)
        n_bins_gt005 = sum(1 for vals in bins.values() if len(vals) >= 3 and (float(np.median(vals)) - med) > 0.05)
        ztf_stats[b] = {
            "n": len(pts), "yr_min": round(1858.878 + float(mjds[0]) / 365.25, 3),
            "yr_max": round(1858.878 + float(mjds[-1]) / 365.25, 3),
            "med": round(med, 3), "mad": round(mad, 4),
            "max_dmag": round(float(np.max(mags) - med), 3),
            "n_gt_0p15": n_faint, "n_30d_bins_gt_0p05": n_bins_gt005,
        }
        for mjd_i, mg_i, _ in pts:
            if abs(mg_i - med) < 0.12:
                base_mjds.append(float(mjd_i))

    base_mjds = np.sort(np.array(base_mjds))
    baseline_yr = (base_mjds[-1] - base_mjds[0]) / 365.25

    # Exact shifted-window period exclusion (0.5 to 11.0 yr, 0.005 yr steps)
    # Observed >=0.15 mag ingress spans MJD 56922.2 (Sep 21) to 57005.2 (Dec 12) = 83.0 d!
    mjd_ing_start = float(mjd_g[ecl][0])
    mjd_ing_end = float(mjd_g[ecl][14])  # Dec 12 plunge
    p_grid = np.linspace(0.5, 11.0, 2101)
    surv_p = []
    for py in p_grid:
        pd = py * 365.25
        killed = False
        for k in range(-22, 23):
            if k == 0:
                continue
            lo = mjd_ing_start + k * pd
            hi = mjd_ing_end + k * pd
            if int(np.sum((base_mjds >= lo) & (base_mjds <= hi))) >= 2:
                killed = True
                break
        if not killed:
            surv_p.append(float(py))

    surv_lt_10p1 = [p for p in surv_p if p < 10.1]
    frac_excluded_lt_10p1 = 100.0 * (1.0 - len(surv_lt_10p1) / int(np.sum(p_grid < 10.1)))
    p_min_any = min(surv_p) if surv_p else 11.0
    p_min_cont = min([p for p in surv_p if p > 9.5], default=11.0)

    # 5. First-principles physical occulter constraints (M* = 1.40 Msun, R* = 1.94 Rsun)
    m_star = sp["mass_flame_msun"][0]
    r_star = sp["radius_flame_rsun"][0]
    r_star_km = r_star * 6.957e5
    # Mean flux during Dec 4-12 plunge (dG = 0.75 -> 1.21 => F = 0.50 -> 0.33, mean F ~ 0.415)
    df_dt_day = 0.415 * (math.log(10.0) / 2.5) * slope_bridge
    v_perp_min_kms = (math.pi / 2.0) * df_dt_day * r_star_km / 86400.0

    models = []
    for P_yr, m2_assumed in [(10.1, 0.1), (15.0, 0.5), (20.0, 1.0), (50.0, 1.0), (100.0, 5.0)]:
        mtot = m_star + m2_assumed
        a_au = (mtot * (P_yr ** 2)) ** (1.0 / 3.0)
        v_orb = 29.785 * math.sqrt(mtot / a_au)
        d_occ_au = (v_orb * dur_min_d * 86400.0) / 1.4959787e8
        # Hill-sphere minimum companion mass if R_disk = 0.5 R_Hill => D_occ = R_Hill = a * (M2/(3*M*))^(1/3)
        m2_hill_msun = 3.0 * m_star * ((d_occ_au / a_au) ** 3)
        models.append({
            "P_yr": P_yr, "m2_assumed_msun": m2_assumed, "a_au": round(a_au, 2),
            "v_orb_kms": round(v_orb, 2), "D_occ_min_au": round(d_occ_au, 2),
            "m2_hill_min_msun": round(m2_hill_msun, 4), "m2_hill_min_mjup": round(m2_hill_msun * 1047.5, 1),
        })

    res = {
        "designation": bundle["designation"],
        "gaia_dr4_source_id": bundle["gaia_dr4_source_id"],
        "twomass_id": bundle["twomass_id"],
        "tic_id": bundle["tic_id"],
        "gaia_photometry": {
            "n_total_transits": int(len(t)),
            "n_eclipse_transits": int(np.sum(ecl)),
            "n_eclipse_sim_bprp": int(np.sum(ecl_sim)),
            "n_post_baseline_transits": int(np.sum(post)),
            "g0_baseline": round(g0, 4), "bp0_baseline": round(bp0, 4), "rp0_baseline": round(rp0, 4),
            "post_mad_g_mag": round(mad_g_post, 4), "post_std_g_mag": round(std_g_post, 4),
            "post_mad_bprp_mag": round(mad_col_post, 4),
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
        },
        "achromaticity_dust_rejection": {
            "ols_origin_dcol_dg": round(s_all, 4), "ols_origin_dcol_dg_err": round(se_all, 4),
            "ols_free_dcol_dg": round(sf_all, 4), "ols_free_dcol_dg_err": round(sef_all, 4),
            "ols_free_intercept": round(cf_all, 4), "ols_free_intercept_err": round(secf_all, 4),
            "bootstrap_dcol_dg_med": round(sb_med, 4), "bootstrap_dcol_dg_95ci": [round(sb_lo, 4), round(sb_hi, 4)],
            "ols_origin_dbp_drp": round(r_all, 4), "ols_origin_dbp_drp_err": round(re_all, 4),
            "bootstrap_dbp_drp_95ci": [round(rb_lo, 4), round(rb_hi, 4)],
            "deep11_dcol_dg": round(s_deep, 4), "deep11_dcol_dg_err": round(se_deep, 4),
            "deep11_dbp_drp": round(r_deep, 4), "deep11_dbp_drp_err": round(re_deep, 4),
            "sigma_vs_ism_dust_dcol": round(sig_vs_ism_col, 1),
            "sigma_vs_1um_dust_dcol": round(sig_vs_1um_col, 1),
            "sigma_vs_ism_dust_ratio": round(sig_vs_ism_ratio, 1),
            "sigma_vs_1um_dust_ratio": round(sig_vs_1um_ratio, 1),
        },
        "host_star_and_sed": {
            "plx_raw_mas": round(plx_raw, 4), "plx_err_mas": round(plx_err, 4),
            "plx_bias_corr_mas": round(plx_corr, 4), "d_bias_corr_pc": round(d_corr_pc, 1),
            "d_gspphot_pc": round(d_gsp_pc, 1), "z_galactic_pc": round(z_gal_pc, 1),
            "teff_K": round(sp["teff_gspphot_K"][0], 1), "logg": round(sp["logg_gspphot"][0], 3),
            "mh": round(sp["mh_gspphot"][0], 3), "mass_flame_msun": round(m_star, 3),
            "radius_flame_rsun": round(r_star, 3), "lum_flame_lsun": round(sp["lum_flame_lsun"][0], 2),
            "age_flame_gyr": round(sp["age_flame_gyr"][0], 2),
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
            "n_ps1_epochs": n_ps1_tot, "n_gaia_post_epochs": int(np.sum(post)),
            "n_ztf_epochs": n_ztf_tot, "n_total_baseline_epochs": int(len(base_mjds)),
            "baseline_span_yr": round(baseline_yr, 2),
            "ps1_band_stats": ps1_stats, "ztf_band_stats": ztf_stats,
            "frac_periods_lt_10p1yr_excluded_pct": round(frac_excluded_lt_10p1, 2),
            "p_min_any_sliver_yr": round(p_min_any, 3),
            "p_min_continuous_yr": round(p_min_cont, 2),
        },
        "physical_occulter_constraints": {
            "flux_plunge_rate_per_day": round(df_dt_day, 4),
            "v_perp_sharp_edge_min_kms": round(v_perp_min_kms, 2),
            "keplerian_scenarios": models,
        },
        "isolation_and_prior_art": {
            "ruwe": round(a4["ruwe"], 4), "blended_transits": a4["blended_transits"],
            "matched_multi_peak_transits": a4["matched_multi_peak_transits"],
            "sea_num_components": a4["sea_num_components"], "sea_power_fraction": a4["sea_power_fraction"],
            "nss_hits": 0, "hr23_cluster_member_hits": bundle["environment"]["hunt_reffert_2023_member_hits"],
            "prior_art_hits": bundle["environment"]["prior_art_hits"],
        },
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
        # Scale bar: 10" = 40 px on 60"->240px resized 2x to 480px -> 10" = 80 px
        draw.line([(28, 444), (108, 444)], fill=(255, 255, 255), width=4)
        draw.text((28, 424), '10" (N up, E left)', fill=(255, 255, 255))
        draw.text((20, 16), "ELG-64 (Gaia DR4 4296045268408315264)", fill=cyan)
        draw.text((20, 34), "PS1 gri 60\"x60\" | G=15.68 F5V | 5.9\" NE nbr G=14.91", fill=(230, 230, 230))
        im.save(out_cut, "WEBP", quality=92)
        print(f"Saved cutout -> {out_cut} ({Path(out_cut).stat().st_size/1024:.1f} KB)")

    # 2. Build crisp 4-panel verification figure (figure.webp)
    plt.rcParams.update({
        "font.size": 10.5, "axes.titlesize": 11.5, "axes.titleweight": "bold",
        "axes.labelsize": 10.5, "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "legend.fontsize": 8.8, "axes.grid": True, "grid.alpha": 0.25,
        "axes.edgecolor": "#333333", "figure.facecolor": "white",
    })
    fig, axs = plt.subplots(2, 2, figsize=(13.6, 9.6), dpi=160)
    fig.suptitle(
        "ELG-64 (2MASS J19325118+0817564 / Gaia DR4 4296045268408315264): ≥157-Day Achromatic Super-Eclipse of a Bare 2.4-Gyr F5V Star",
        fontsize=11.2, fontweight="bold", y=0.982, color="#111111"
    )

    arr = bundle["gaia_dr4_epoch_phot"]
    t = np.array([r[0] for r in arr], float)
    g = np.array([r[1] for r in arr], float)
    ge = np.array([r[2] for r in arr], float)
    bp = np.array([np.nan if r[3] is None else float(r[3]) for r in arr], float)
    rp = np.array([np.nan if r[4] is None else float(r[4]) for r in arr], float)
    yr = 2010.0 + t / 365.25
    g0 = res["gaia_photometry"]["g0_baseline"]
    bp0 = res["gaia_photometry"]["bp0_baseline"]
    rp0 = res["gaia_photometry"]["rp0_baseline"]
    dg, dbp, drp = g - g0, bp - bp0, rp - rp0
    dcol = dbp - drp

    # --- Panel A: 15.4-Year Combined PS1 + Gaia + ZTF Baseline ---
    ax = axs[0, 0]
    for b, col, lab in [("r", "#5C8A8A", "PS1 r/g/i/z/y (80 ep)"), ("g", "#5C8A8A", None), ("i", "#5C8A8A", None), ("z", "#5C8A8A", None), ("y", "#5C8A8A", None)]:
        pts = bundle["ps1_dr2_epochs"].get(b, [])
        if pts:
            mj = np.array([p[0] for p in pts]); mg = np.array([p[1] for p in pts])
            med = np.median(mg)
            ok = np.abs(mg - med) < 0.12
            ax.scatter(1858.878 + mj[ok] / 365.25, mg[ok] - med, s=14, c=col, alpha=0.65, label=lab, zorder=2)
    for b, col, lab in [("zr", "#E07A5F", "ZTF zr (1,393 ep, MAD=0.014)"), ("zg", "#3D405B", "ZTF zg (600 ep, MAD=0.014)")]:
        pts = bundle["ztf_dr23_epochs"].get(b, [])
        if pts:
            mj = np.array([p[0] for p in pts]); mg = np.array([p[1] for p in pts])
            med = np.median(mg)
            ax.scatter(1858.878 + mj / 365.25, mg - med, s=7, c=col, alpha=0.35, label=lab, zorder=2)
    ax.scatter(yr, dg, s=26, c="#0B5394", edgecolors="white", linewidths=0.35, label="Gaia DR4 G (75 tr, post-MAD=0.0027)", zorder=4)
    ax.axhline(0.0, color="#666666", lw=0.9, ls="--")
    ax.axhline(THERMO_EB_LIMIT, color="#B22222", lw=1.1, ls=":", label="Max equal-color MS+MS EB (0.753 mag)")
    ax.axvspan(2014.65, 2015.20, color="#FFD166", alpha=0.25, zorder=1)
    ax.invert_yaxis()
    ax.set_xlim(2009.0, 2025.3)
    ax.set_ylim(1.42, -0.18)
    ax.set_xlabel("Year")
    ax.set_ylabel("Δmag relative to baseline")
    ax.set_title("(A) 15.4-Year Multi-Survey Baseline (2,190 Epochs, P > 10.1 yr)")
    ax.legend(loc="lower right", frameon=True, framealpha=0.92)

    # --- Panel B: Zoomed 2014.7 - 2015.3 Two-Tier Achromatic Super-Eclipse ---
    ax = axs[0, 1]
    zm = (t >= 1710) & (t <= 1985)
    t_rel = t[zm] - t[0]
    ax.errorbar(t_rel, dg[zm], yerr=ge[zm], fmt="o-", color="#111111", ms=5.5, lw=1.2, label="Gaia G (18 dip transits)", zorder=5)
    okb = zm & np.isfinite(dbp); okr = zm & np.isfinite(drp)
    ax.scatter(t[okb] - t[0], dbp[okb], s=42, marker="^", color="#1E88E5", alpha=0.85, label="Gaia BP (blue)", zorder=4)
    ax.scatter(t[okr] - t[0], drp[okr], s=42, marker="v", color="#D81B60", alpha=0.85, label="Gaia RP (red)", zorder=4)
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
    ax.legend(loc="lower right", frameon=True, framealpha=0.92, fontsize=8.3)

    # --- Panel C: Color-Depth Diagram (Dust Rejection at 55.6 sigma!) ---
    ax = axs[1, 0]
    ecl_sim = (t < 1890.0) & (dg > 0.05) & np.isfinite(dcol)
    post_sim = (t > 1950.0) & np.isfinite(dcol)
    xg = np.linspace(0.0, 1.32, 100)
    ax.plot(xg, 0.48 * xg, "--", color="#C0392B", lw=1.8, label="Standard ISM / fine Mie dust (slope +0.48; ruled out 55.6σ)")
    ax.plot(xg, 0.25 * xg, "-.", color="#E67E22", lw=1.6, label="Large 1 μm silicate dust (slope +0.25; ruled out 28.2σ)")
    ax.plot(xg, 0.0 * xg, ":", color="#2E7D32", lw=1.5, label="Strictly gray opaque solid occulter (slope 0.00)")
    s_all = res["achromaticity_dust_rejection"]["ols_origin_dcol_dg"]
    se_all = res["achromaticity_dust_rejection"]["ols_origin_dcol_dg_err"]
    ax.plot(xg, s_all * xg, "-", color="#0B5394", lw=2.0, label=f"ELG-64 fit: +{s_all:.4f} ± {se_all:.4f} (ΔBP/ΔRP = {res['achromaticity_dust_rejection']['ols_origin_dbp_drp']:.3f})")
    ax.fill_between(xg, (s_all - 2 * se_all) * xg, (s_all + 2 * se_all) * xg, color="#0B5394", alpha=0.16)
    ax.scatter(dg[post_sim], dcol[post_sim], s=14, c="#AAAAAA", alpha=0.6, label=f"Post-eclipse baseline (N={int(post_sim.sum())})", zorder=2)
    ax.errorbar(dg[ecl_sim], dcol[ecl_sim], yerr=res["gaia_photometry"]["post_mad_bprp_mag"],
                fmt="o", color="#0B5394", ecolor="#5C85B8", ms=5.8, capsize=2, label=f"Eclipse transits (N={int(ecl_sim.sum())})", zorder=5)
    ax.set_xlim(-0.06, 1.32)
    ax.set_ylim(-0.14, 0.68)
    ax.set_xlabel("Eclipse depth ΔG (mag)")
    ax.set_ylabel("Color change Δ(BP − RP) (mag)")
    ax.set_title("(C) Achromaticity Proof: Fine Dust Ruled Out at 55.6σ")
    ax.legend(loc="upper left", frameon=True, framealpha=0.93, fontsize=8.3)

    # --- Panel D: Bare Mature F5V Photosphere SED (PS1 + Gaia + 2MASS + AllWISE) ---
    ax = axs[1, 1]
    # Plot lambda*F_lambda [erg/s/cm^2] in log space vs wavelength [um]
    # Zero points (Vega for 2MASS/WISE/Gaia; AB for PS1):
    # 1 Jy * (c / 1 um) = 1e-23 erg/s/cm^2/Hz * 2.99792458e14 Hz = 2.99792458e-9 erg/s/cm^2!
    def ab_lfl(lam_um, mag):
        return (2.99792458e-9 * 3631.0 / lam_um) * (10.0 ** (-0.4 * mag))
    def vega_lfl(lam_um, f0_jy, mag):
        return (2.99792458e-9 * f0_jy / lam_um) * (10.0 ** (-0.4 * mag))

    ps1_m = bundle["sed_obs"]["ps1_mean"]
    tm = bundle["sed_obs"]["twomass"]
    aw = bundle["sed_obs"]["allwise_target"]
    pred = res["host_star_and_sed"]["pred_mags_gspphot"]

    obs_pts = [
        (0.481, ab_lfl(0.481, ps1_m["g"]), "PS1"),
        (0.617, ab_lfl(0.617, ps1_m["r"]), "PS1"),
        (0.752, ab_lfl(0.752, ps1_m["i"]), "PS1"),
        (0.866, ab_lfl(0.866, ps1_m["z"]), "PS1"),
        (0.962, ab_lfl(0.962, ps1_m["y"]), "PS1"),
        (1.235, vega_lfl(1.235, 1594.0, tm["J"]), "2MASS"),
        (1.662, vega_lfl(1.662, 1024.0, tm["H"]), "2MASS"),
        (2.159, vega_lfl(2.159, 666.7, tm["Ks"]), "2MASS"),
        (3.353, vega_lfl(3.353, 309.5, aw["W1"]), "AllWISE"),
        (4.603, vega_lfl(4.603, 171.8, aw["W2"]), "AllWISE"),
    ]
    pred_pts = [
        (0.623, vega_lfl(0.623, 3228.0, pred["G"])),
        (1.235, vega_lfl(1.235, 1594.0, pred["J"])),
        (1.662, vega_lfl(1.662, 1024.0, pred["H"])),
        (2.159, vega_lfl(2.159, 666.7, pred["Ks"])),
        (3.353, vega_lfl(3.353, 309.5, pred["W1"])),
        (4.603, vega_lfl(4.603, 171.8, pred["W2"])),
    ]
    ax.plot([p[0] for p in pred_pts], [p[1] for p in pred_pts], "--", color="#222222", lw=1.6, label="Gaia DR4 GSP-Phot bare 6,525 K F5V (A_V=0.95)", zorder=3)
    for tag, col, mk in [("PS1", "#1E88E5", "s"), ("2MASS", "#2E7D32", "o"), ("AllWISE", "#E65100", "D")]:
        sub = [p for p in obs_pts if p[2] == tag]
        lbl = {"PS1": "Pan-STARRS1 grizy", "2MASS": "2MASS JHKs (Qflg=AAA; Ks match 0.005m)", "AllWISE": "AllWISE W1/W2 (W1−W2=−0.002; 5.8\" nbr wing)"}[tag]
        ax.scatter([p[0] for p in sub], [p[1] for p in sub], s=50, c=col, marker=mk, edgecolors="white", linewidths=0.5, label=lbl, zorder=5)
    # W3 upper limit arrow
    w3_lfl = vega_lfl(11.56, 31.67, aw["W3_ul"])
    ax.scatter([11.56], [w3_lfl], s=55, c="#E65100", marker="v", zorder=5, label="AllWISE W3 > 12.61 (non-detection)")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.38, 16.0)
    ax.set_ylim(2.0e-14, 2.5e-11)
    ax.set_xlabel("Wavelength λ (μm)")
    ax.set_ylabel("λ F_λ (erg s⁻¹ cm⁻²)")
    ax.set_title("(D) Bare F5V Photosphere SED (No Hot/Warm Dust Excess)")
    ax.text(0.03, 0.06,
            "Host: 1.40 M☉, 1.94 R☉, 2.41 Gyr F5V (d=2.72 kpc, z=−251 pc)\n"
            "EW(Hα) = +0.38±0.23 nm (no emission) · 0 H&R23 clusters · RUWE=1.066\n"
            "AllSource SEA: 1 component, 0/79 multipeak, 0/79 blended",
            transform=ax.transAxes, fontsize=8.3, bbox=dict(boxstyle="round,pad=0.32", fc="#F7F9FC", ec="#B0BEC5"))
    ax.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.0)

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    import io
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
    print(f"  Host F5V: Teff={hs['teff_K']} K, logg={hs['logg']}, M={hs['mass_flame_msun']} Msun, R={hs['radius_flame_rsun']} Rsun, age={hs['age_flame_gyr']} Gyr, d={hs['d_gspphot_pc']} pc (bias-corr {hs['d_bias_corr_pc']} pc), z={hs['z_galactic_pc']} pc")
    print(f"  Gaia DR4 LC: N={gp['n_total_transits']} transits ({gp['n_eclipse_transits']} eclipse, {gp['n_post_baseline_transits']} post-baseline MAD={gp['post_mad_g_mag']} mag, {gp['post_outliers_gt002_1sig']} >0.02m outliers)")
    print(f"  Super-eclipse: duration >= {gp['duration_min_days']} d (recovery by {gp['duration_to_recovery_days']} d), max dG={gp['max_dg_mag']}±{gp['max_dg_err_mag']} mag ({gp['flux_blocked_min_pct']}% blocked, +{gp['excess_over_eb_ceiling_mag']} mag above detached MS+MS EB limit)")
    print(f"  Two-tier ingress: outer shelf {gp['shelf_slope_mag_per_day']:+.5f} mag/d | core plunge Dec4={gp['plunge_dec4_mag_per_day']:+.4f}, 8d={gp['plunge_8d_bridge_mag_per_day']:+.4f}, Dec12={gp['plunge_dec12_mag_per_day']:+.4f} mag/d")
    print(f"  Achromaticity (17 dip tr): d(BP-RP)/dG = {ac['ols_origin_dcol_dg']:+.4f}±{ac['ols_origin_dcol_dg_err']:.4f} (free-int {ac['ols_free_dcol_dg']:+.4f}±{ac['ols_free_dcol_dg_err']:.4f}; boot 95% CI {ac['bootstrap_dcol_dg_95ci']})")
    print(f"  dBP/dRP = {ac['ols_origin_dbp_drp']:.4f}±{ac['ols_origin_dbp_drp_err']:.4f} | Rejects ISM dust (+0.48/1.85) at {ac['sigma_vs_ism_dust_dcol']}s / {ac['sigma_vs_ism_dust_ratio']}s; 1um dust (+0.25) at {ac['sigma_vs_1um_dust_dcol']}s")
    print(f"  Deep 11 transits (0.73-1.21m): d(BP-RP)/dG = {ac['deep11_dcol_dg']:+.4f}±{ac['deep11_dcol_dg_err']:.4f}, dBP/dRP = {ac['deep11_dbp_drp']:.4f}±{ac['deep11_dbp_drp_err']:.4f}")
    print(f"  Bare SED: Ks_obs={hs['obs_ks_mag']} vs pred={hs['pred_mags_gspphot']['Ks']} (resid {hs['ks_obs_minus_pred']:+.4f}m), (H-Ks)0={hs['hk0_mag']:+.3f}±{hs['hk0_err']:.3f}, W1-W2={hs['w1_minus_w2']:+.3f}±{hs['w1_minus_w2_err']:.3f}, EW(Ha)={hs['ew_halpha_nm']:+.3f}±{hs['ew_halpha_err_nm']:.3f} nm")
    print(f"  15.4-yr Baseline ({ms['n_total_baseline_epochs']} epochs: {ms['n_ps1_epochs']} PS1 + {ms['n_gaia_post_epochs']} Gaia + {ms['n_ztf_epochs']} ZTF): {ms['frac_periods_lt_10p1yr_excluded_pct']}% of P < 10.1 yr excluded (P_min_cont = {ms['p_min_continuous_yr']} yr)")
    print(f"  Occulter physics: v_perp_min >= {ph['v_perp_sharp_edge_min_kms']} km/s | P=10.1-50 yr -> D_occ >= {ph['keplerian_scenarios'][3]['D_occ_min_au']}-{ph['keplerian_scenarios'][0]['D_occ_min_au']} AU")
    print(f"Wrote verified results -> {HERE / 'results.json'}")

    if args.make_plate:
        out_fig = Path(args.out_fig) if args.out_fig else (HERE / "figure.webp")
        out_cut = Path(args.out_cut) if args.out_cut else (HERE / "cutout.webp")
        make_plate_and_cutout(bundle, res, out_fig, out_cut, args.raw_cutout)


if __name__ == "__main__":
    main()
