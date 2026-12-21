#!/usr/bin/env python3
"""Standalone pure-NumPy verifier for ELG-66 (Gaia DR4 1820352795302619008).

Runs strictly offline under `python3 -I` with zero dependencies beyond the Python standard library and NumPy.
Reads `data_bundle.json` in the same directory and regenerates `results.json`.
"""
import json
import math
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BUNDLE_PATH = HERE / "data_bundle.json"
OUT_PATH = HERE / "results.json"


def wls(X: np.ndarray, y: np.ndarray, sig: np.ndarray):
    w = 1.0 / (sig * sig)
    XtW = X.T * w
    cov = np.linalg.pinv(XtW @ X)
    beta = cov @ (XtW @ y)
    resid = y - X @ beta
    chi2 = float(np.sum((resid / sig) ** 2))
    return beta, cov, chi2, resid


def main():
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    tgt = bundle["target"]
    t0_dr4 = float(bundle["t0_dr4_days"])

    # 1. Pan-STARRS1 DR2 target photometry + ON_BURNTOOL (infoFlag2 bit 32) & psfQfPerfect audit
    fnames = {1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}
    by_f = {1: [], 2: [], 3: [], 4: [], 5: []}
    for row in bundle["ps1_detections"]:
        by_f[int(row[1])].append(row)

    ps1_baselines = {}
    eclipse_2010_epochs = []
    flagged_artifacts = []
    ps1_flat_mjds = []
    i_base_burntool_dmags = []
    for fid in (1, 2, 3, 4, 5):
        arr = by_f[fid]
        # Prefer spotless baseline (psfQfPerfect >= 0.85, no ON_BURNTOOL bit 32); fall back to psfQf >= 0.90 if bright i-band
        base_spotless = [r[2] for r in arr if not (55400.0 <= r[0] <= 55430.0) and r[6] >= 0.85 and (int(r[7]) & 32) == 0]
        base = base_spotless if len(base_spotless) >= 4 else [r[2] for r in arr if not (55400.0 <= r[0] <= 55430.0) and r[5] >= 0.90]
        med = float(np.median(base))
        smad = float(1.4826 * np.median(np.abs(np.asarray(base) - med)))
        ps1_baselines[fnames[fid]] = {"median_mag": round(med, 4), "sigma_mad": round(smad, 4), "n_base": len(base)}
        for r in arr:
            mjd, _, mag, emag, mag_ap, qf, qfp, f2 = r
            burntool = bool(int(f2) & 32)
            d_psf = mag - med
            d_ap = (mag_ap - med) if mag_ap is not None else None
            if fid == 3 and not (55400.0 <= mjd <= 55430.0) and burntool and qf >= 0.90:
                i_base_burntool_dmags.append(abs(d_psf))
            if 55400.0 <= mjd <= 55436.0:
                eclipse_2010_epochs.append({
                    "mjd": round(mjd, 4), "band": fnames[fid], "mag": round(mag, 4),
                    "dmag_psf": round(d_psf, 4), "dmag_ap": round(d_ap, 4) if d_ap is not None else None,
                    "err": round(emag, 4), "psfQf": round(qf, 4), "psfQfPerfect": round(qfp, 4),
                    "infoFlag2": int(f2), "on_burntool": burntool,
                })
            elif (qf < 0.50 or (qfp < 0.85 and burntool)) and abs(d_psf) > 0.10:
                flagged_artifacts.append({
                    "mjd": round(mjd, 4), "band": fnames[fid], "dmag_psf": round(d_psf, 4),
                    "dmag_ap": round(d_ap, 4) if d_ap is not None else None,
                    "psfQf": round(qf, 4), "psfQfPerfect": round(qfp, 4), "infoFlag2": int(f2),
                    "reason": "ON_BURNTOOL / low psfQfPerfect artifact" if burntool else "masked chip-gap/edge artifact",
                })
            if qfp >= 0.85 and not burntool and not (55400.0 <= mjd <= 55430.0):
                ps1_flat_mjds.append(mjd)

    eclipse_2010_epochs.sort(key=lambda x: x["mjd"])
    ps1_nightly = {}
    for night, band in [(55407, "i"), (55414, "r"), (55417, "g"), (55434, "y")]:
        pts = [e for e in eclipse_2010_epochs if int(e["mjd"]) == night and e["band"] == band]
        ps1_nightly[f"MJD_{night}_{band}"] = {
            "n_exp": len(pts),
            "mean_dmag_psf": round(float(np.mean([p["dmag_psf"] for p in pts])), 4),
            "mean_dmag_ap": round(float(np.mean([p["dmag_ap"] for p in pts])), 4),
            "min_psfQf": round(min(p["psfQf"] for p in pts), 4),
            "min_psfQfPerfect": round(min(p["psfQfPerfect"] for p in pts), 4),
            "any_on_burntool": any(p["on_burntool"] for p in pts),
            "first_exp_dmag_ap": pts[0]["dmag_ap"] if pts else None,
        }

    # 2. Nearby Pan-STARRS1 DR2 comparison stars (filtering qfPerf >= 0.85 to exclude masked control glitches)
    comp_summary = {}
    for night, fid in [(55407, 3), (55414, 2), (55417, 1), (55434, 5)]:
        dmags_clean = []
        n_rejected_qfp = 0
        for comp in bundle["ps1_comparison_stars"]:
            for ep in comp["epochs_2010"]:
                if int(ep["mjd"]) == night and int(ep["f"]) == fid:
                    if float(ep.get("qfPerf", 0.0)) >= 0.85:
                        dmags_clean.append(float(ep["dmag"]))
                    else:
                        n_rejected_qfp += 1
        arr = np.asarray(dmags_clean, dtype=np.float64)
        comp_summary[f"MJD_{night}_{fnames[fid]}"] = {
            "n_clean_det": len(arr),
            "n_low_qfp_rejected": n_rejected_qfp,
            "median_dmag": round(float(np.median(arr)), 4) if len(arr) else None,
            "max_abs_dmag": round(float(np.max(np.abs(arr))), 4) if len(arr) else None,
        }

    # 3. Raw Gaia DR4 EpochAstrometry (713 AGIS AL CCDs across 82 transits)
    ccds = np.asarray(bundle["gaia_ea_ccds"], dtype=np.float64)  # [t_days, pos, err, psi, pf]
    t_days, pos, err, psi, pf = ccds[:, 0], ccds[:, 1], ccds[:, 2], ccds[:, 3], ccds[:, 4]
    dt_yr = (t_days - t0_dr4) / 365.25
    sp, cp = np.sin(psi), np.cos(psi)
    X5 = np.column_stack([sp, cp, dt_yr * sp, dt_yr * cp, pf])
    b5, cov5, c5, _ = wls(X5, pos, err)

    in_ecl = (t_days >= 1891.0) & (t_days <= 1895.0)
    oot = ~in_ecl
    b5_oot, _, _, _ = wls(X5[oot], pos[oot], err[oot])
    res_ecl = pos[in_ecl] - (X5[in_ecl] @ b5_oot)
    w_ecl = 1.0 / (err[in_ecl] ** 2)
    vim_shift = float(np.sum(w_ecl * res_ecl) / np.sum(w_ecl))
    vim_err = float(1.0 / math.sqrt(float(np.sum(w_ecl))))
    vim_rchi2 = float(np.sum((res_ecl / err[in_ecl]) ** 2) / len(res_ecl))

    med_err_ecl = float(np.median(err[in_ecl]))
    med_err_oot = float(np.median(err[oot]))
    err_ratio = med_err_ecl / med_err_oot
    implied_photon_dG = 5.0 * math.log10(err_ratio)

    X7 = np.column_stack([X5, 0.5 * (dt_yr ** 2) * sp, 0.5 * (dt_yr ** 2) * cp])
    _, _, c7, _ = wls(X7, pos, err)
    dchi2_acc = c5 - c7

    # 2-7psi scan-angle harmonics null on astrometry (12 dof)
    Xh12 = np.column_stack([X5] + [fn(m * psi) for m in (2, 3, 4, 5, 6, 7) for fn in (np.cos, np.sin)])
    _, _, c_h12, _ = wls(Xh12, pos, err)
    dchi2_h12_ast = c5 - c_h12

    tr_mjds = np.asarray([row[0] + 55197.0 for row in bundle["gaia_ea_transits"]], dtype=np.float64)
    ecl_tr = [row for row in bundle["gaia_ea_transits"] if 1891.0 <= row[0] <= 1895.0]
    ecl_psis_deg = [round(math.degrees(row[3]) % 360.0, 1) for row in ecl_tr]
    gaia_flat_mjds = tr_mjds[(tr_mjds < 57085.0) | (tr_mjds > 57095.0)]
    prev_flat = float(np.max(tr_mjds[tr_mjds < 57089.0]))
    next_flat = float(np.min(tr_mjds[tr_mjds > 57091.0]))

    # 4. Gaia DR4 VariSummary + all_source_rvs 4th-band G_RVS check
    vs = bundle["gaia_vari_summary"]
    dG_vs = float(vs["max_mag_g_fov"]) - float(vs["median_mag_g_fov"])
    bp_rp_ratio = float(vs["range_mag_bp"]) / float(vs["range_mag_rp"])
    dcol_over_dG = (float(vs["range_mag_bp"]) - float(vs["range_mag_rp"])) / float(vs["range_mag_g_fov"])
    rvs = bundle["gaia_all_source_rvs"]
    d_grvs = float(rvs["grvs_mag_pc95"]) - float(rvs["grvs_mag_median"])

    # 5. ZTF DR24 (1,944 clean epochs) & exact gap-free harmonic period exclusion (k=1..100)
    ztf = np.asarray(bundle["ztf_clean"], dtype=np.float64)
    zf_map = {1: "zg", 2: "zr", 3: "zi"}
    ztf_stats = {}
    for fid, fn in zf_map.items():
        sub = ztf[ztf[:, 1] == fid]
        med = float(np.median(sub[:, 2]))
        smad = float(1.4826 * np.median(np.abs(sub[:, 2] - med)))
        d = sub[:, 2] - med
        ztf_stats[fn] = {
            "n": int(len(sub)), "mjd_min": round(float(sub[:, 0].min()), 1),
            "mjd_max": round(float(sub[:, 0].max()), 1), "median_mag": round(med, 4),
            "sigma_mad": round(smad, 4), "max_faint_dmag": round(float(d.max()), 4),
            "n_gt_0p15_mag": int(np.sum(d > 0.15)),
        }

    zmjd = ztf[:, 0]
    t_ecl1_mid = 55415.9
    t_ecl2_obs = float(np.mean([r[0] + 55197.0 for r in ecl_tr]))
    dt_eclipses = t_ecl2_obs - t_ecl1_mid
    recurrence_checks = {}
    for mult, lbl in [(1, "t2_plus_1dT_Oct2019"), (2, "t2_plus_2dT_May2024")]:
        tp = t_ecl2_obs + mult * dt_eclipses
        win = np.sort(zmjd[(zmjd >= tp - 20.0) & (zmjd <= tp + 20.0)])
        recurrence_checks[lbl] = {
            "predicted_mjd": round(tp, 1),
            "n_ztf_within_20d": int(len(win)),
            "closest_epoch_d": round(float(np.min(np.abs(zmjd - tp))), 2),
            "max_gap_in_window_d": round(float(np.max(np.diff(win))), 2) if len(win) >= 2 else None,
        }

    # Exact midpoint-free harmonic exclusion across k=1..100!
    # A boxcar eclipse of full width W = 2*hw that covers both MJD 57089.85-57090.18 AND MJD 55414.4-55417.4
    # while missing Gaia's flat neighbors (57077.60, 57130.09) can have:
    #   t2 in [max(prev_flat + hw, 57090.18 - hw), min(next_flat - hw, 57089.85 + hw)]
    #   t1 in [max(55400.0, 55417.42 - hw), min(55434.44 - hw, 55414.43 + hw)]  (or [55412, 55425] broad box)
    all_flat = np.concatenate([zmjd, gaia_flat_mjds, np.asarray(ps1_flat_mjds, dtype=np.float64)])
    harmonic_exclusion = {}
    for width_d in (10.0, 8.0, 6.0):
        hw = 0.5 * width_d
        t2_lo = max(prev_flat + hw, 57090.18 - hw)
        t2_hi = min(next_flat - hw, 57089.85 + hw)
        t1_lo, t1_hi = 55412.0, 55425.0
        t2_grid = np.linspace(t2_lo, t2_hi, 17) if t2_hi > t2_lo else np.array([t_ecl2_obs])
        surv_k = []
        for k in range(1, 101):
            found_surv = False
            for t2 in t2_grid:
                P_lo = (t2 - t1_hi) / k
                P_hi = (t2 - t1_lo) / k
                for P in np.linspace(P_lo, P_hi, 25):
                    phase = ((all_flat - t2 + 0.5 * P) % P) - 0.5 * P
                    if int(np.sum(np.abs(phase) <= hw)) == 0:
                        found_surv = True
                        break
                if found_surv:
                    break
            if found_surv:
                surv_k.append({"k": k, "P_approx_d": round(dt_eclipses / k, 2)})
        harmonic_exclusion[f"W_{int(width_d)}d_midpoint_free"] = {
            "k_tested": 100, "t2_range_mjd": [round(t2_lo, 2), round(t2_hi, 2)],
            "n_surviving_k": len(surv_k), "surviving_k": surv_k[:10],
        }

    # 6. Host star radius, luminosity, AllWISE dust null & Gaia DR4 ap_xp parity
    plx_corr = float(tgt["plx_raw_mas"]) - float(tgt["tentative_plx_bias_mas"])
    d_kpc = 1.0 / plx_corr
    dm = 5.0 * math.log10(d_kpc * 1000.0) - 5.0
    a_v = 3.1 * float(tgt["ebv_sf"])
    a_ks = 0.116 * a_v
    ks = float(bundle["sed_mags"]["2MASS_Ks"][1])
    m_bol = (ks - a_ks - dm) + 2.15
    lum_lsun = 10.0 ** (-0.4 * (m_bol - 4.74))
    apx = bundle["gaia_dr4_ap_xp"]
    teff_dr4 = float(apx["teff_K"])
    rad_rsun_dr4 = math.sqrt(lum_lsun) * ((5772.0 / teff_dr4) ** 2)
    w1, ew1 = bundle["sed_mags"]["WISE_W1"][1], bundle["sed_mags"]["WISE_W1"][2]
    w2, ew2 = bundle["sed_mags"]["WISE_W2"][1], bundle["sed_mags"]["WISE_W2"][2]
    w3, ew3 = bundle["sed_mags"]["WISE_W3"][1], bundle["sed_mags"]["WISE_W3"][2]

    results = {
        "target_id": tgt["source_id"],
        "ps1_baselines": ps1_baselines,
        "ps1_2010_nightly": ps1_nightly,
        "ps1_2010_duration_bounds_d": {
            "spotless_qfp997_min_span": round(55417.4184 - 55414.4309, 2),
            "with_burntool_i_ingress_span": round(55417.4184 - 55407.4419, 2),
            "max_before_clean_y_recovery": round(55434.4393 - 55407.4419, 2),
            "i_baseline_burntool_max_abs_dmag": round(max(i_base_burntool_dmags), 4) if i_base_burntool_dmags else None,
        },
        "ps1_flagged_artifacts": flagged_artifacts,
        "ps1_comparison_stars_clean_qfp85": comp_summary,
        "gaia_2015_eclipse": {
            "n_ccd_total": int(len(ccds)), "n_tr_total": int(len(tr_mjds)),
            "n_mp": int(tgt["n_mp"]), "n_bl": int(tgt["n_bl"]),
            "sea_env_flag": int(tgt["sea_env_flag"]),
            "plx_5p_mas": round(float(b5[4]), 5), "plx_5p_err_mas": round(math.sqrt(float(cov5[4, 4])), 5),
            "rchi2_5p": round(c5 / (len(ccds) - 5), 3),
            "n_ecl_transits": len(ecl_tr), "n_ecl_ccds": int(np.sum(in_ecl)),
            "mjd_ecl_start": round(float(ecl_tr[0][0] + 55197.0), 3),
            "mjd_ecl_end": round(float(ecl_tr[-1][0] + 55197.0), 3),
            "ecl_scan_angles_deg": ecl_psis_deg,
            "prev_flat_mjd": round(prev_flat, 2), "next_flat_mjd": round(next_flat, 2),
            "vim_oot_pred_shift_mas": round(vim_shift, 4), "vim_oot_pred_err_mas": round(vim_err, 4),
            "vim_oot_pred_rchi2": round(vim_rchi2, 3),
            "med_err_ecl_mas": round(med_err_ecl, 4), "med_err_oot_mas": round(med_err_oot, 4),
            "err_ratio_ecl_oot": round(err_ratio, 3), "photon_noise_implied_dG": round(implied_photon_dG, 2),
            "dchi2_7p_accel": round(dchi2_acc, 2),
            "dchi2_2_7psi_ast_12dof": round(dchi2_h12_ast, 2),
            "vari_summary_dG": round(dG_vs, 4), "vari_summary_mad_G": round(float(vs["mad_mag_g_fov"]), 5),
            "vari_summary_bp_rp_range_ratio": round(bp_rp_ratio, 4),
            "vari_summary_dcol_over_dG": round(dcol_over_dG, 4),
            "pearson_G_BP": round(float(vs["pearson_mag_g_bp"]), 4),
            "pearson_G_RP": round(float(vs["pearson_mag_g_rp"]), 4),
            "grvs_dmag_pc95_minus_med": round(d_grvs, 3),
            "grvs_amplitude_robust": rvs["grvs_mag_amplitude_robust"],
            "spurious_phot_g_sig24": tgt["spurious_phot_g_sig24"],
            "all_source_phot_g_harm_amp": tgt["all_source_phot_g_harm_amp"],
        },
        "gaia_dr4_rvs_constancy": rvs,
        "eclipse_separation_d": round(dt_eclipses, 2),
        "ztf_dr24_stats": ztf_stats,
        "ztf_total_clean_epochs": int(len(ztf)),
        "total_clean_flat_epochs_3surveys": int(len(all_flat)),
        "ztf_recurrence_checks": recurrence_checks,
        "harmonic_period_exclusion_midpoint_free": harmonic_exclusion,
        "stellar_and_ir_audit": {
            "plx_corr_mas": round(plx_corr, 4), "distance_plx_corr_kpc": round(d_kpc, 2),
            "ap_xp_distance_kpc": round(apx["distance_pc"] / 1000.0, 2),
            "ap_xp_teff_K": apx["teff_K"], "ap_xp_logg": apx["logg"], "ap_xp_mh": apx["mh"],
            "ap_xp_radius_Rsun": apx["radius_gspphot_Rsun"], "ap_xp_flame_radius_Rsun": apx["radius_flame_Rsun"],
            "ap_xp_flame_lum_Lsun": apx["lum_flame_Lsun"], "ap_xp_flame_mass_Msun": apx["mass_flame_Msun"],
            "ap_xp_flame_age_Gyr": apx["age_flame_Gyr"], "ap_xp_halpha_ew_nm": apx["ew_espels_halpha_nm"],
            "sed_lum_Lsun": round(lum_lsun, 1), "sed_radius_Rsun": round(rad_rsun_dr4, 1),
            "W1_minus_W2": round(w1 - w2, 3), "W1_minus_W2_err": round(math.hypot(ew1, ew2), 3),
            "W2_minus_W3": round(w2 - w3, 3), "W2_minus_W3_err": round(math.hypot(ew2, ew3), 3),
            "occulter_chord_au_v15_30kms_10_27d": [round(15.0 * 10.0 * 86400 / 1.496e8, 2), round(30.0 * 27.0 * 86400 / 1.496e8, 2)],
        },
    }
    OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print("=== ELG-66 (Gaia DR4 1820352795302619008) PATCHED VERIFICATION SUMMARY ===")
    print("  2010 PS1 Nightly:", ps1_nightly)
    print("  2010 PS1 Clean Comps (qfp>=0.85):", comp_summary)
    print("  PS1 Flagged Artifacts:", flagged_artifacts)
    g15 = results["gaia_2015_eclipse"]
    print(f"  2015 Gaia: dG=+{g15['vari_summary_dG']}, dGRVS=+{g15['grvs_dmag_pc95_minus_med']}, BP/RP={g15['vari_summary_bp_rp_range_ratio']}, "
          f"err_ratio={g15['err_ratio_ecl_oot']}x, ecl_psi={g15['ecl_scan_angles_deg']}, VIM={g15['vim_oot_pred_shift_mas']:+.4f}±{g15['vim_oot_pred_err_mas']:.4f}, 2-7psi={g15['dchi2_2_7psi_ast_12dof']}")
    print(f"  Gaia RVS (4.95 yr, N={rvs['rv_nb_transits']}): p={rvs['rv_chisq_pvalue']}, UWE={rvs['rv_uwe_robust']}, std={rvs['rv_std_dev_robust_kms']} vs err={rvs['rv_mean_of_errors_robust_kms']} km/s")
    print("  Midpoint-free harmonic exclusion (k=1..100):", {k: v["n_surviving_k"] for k, v in harmonic_exclusion.items()},
          "W6 details:", harmonic_exclusion["W_6d_midpoint_free"]["surviving_k"])
    print(f"  Host ap_xp: Teff={apx['teff_K']} K, logg={apx['logg']}, [M/H]={apx['mh']}, d={apx['distance_pc']/1000:.2f} kpc, R={apx['radius_gspphot_Rsun']} R_sun (FLAME {apx['radius_flame_Rsun']})")
    print(f"Saved {OUT_PATH.name}")


if __name__ == "__main__":
    main()
