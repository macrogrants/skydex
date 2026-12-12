"""The independent test (check C3): does Gaia DR4's own epoch astrometry show the acceleration that the Roman
offset predicted? Run on the target, on comparison white dwarfs, and on stars with a published acceleration.

Reads:  epoch CSV files (gaia_epoch_fetch.py), gaia_target.csv, gaia_controls.csv, gaia_positives.csv,
        prereg.json (the prediction and decision rule written on 2026-12-10), roman_summary.json (my own
        re-measurement of the Roman offset).
Writes: one JSON with the target's fits, the calibration from comparison stars, the false-positive counts, the
        injection-recovery rate, the recovery of published accelerations, and robustness checks (drop one year,
        transit bootstrap, each field of view alone, blend model, circular-orbit scan).

Usage: python gaia_epoch_test.py <epoch dir> <checks dir> <out.json>
"""
import csv, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaia_epoch_lib as L

SID = "2080412755816404224"
PERIODS = np.exp(np.linspace(math.log(1.5), math.log(60.0), 40))
RNG = np.random.default_rng(20261211)


def path(edir, sid):
    return os.path.join(edir, f"EPOCH_ASTROMETRY_Gaia_DR4_{sid}.csv")


def accel(d, colour, harmonics=False):
    """7-parameter fit: returns a (2), clustered covariance (2x2), raw chi-square drop against the single-star fit."""
    A5, _ = L.design(d, "single", colour, harmonics=harmonics)
    A7, n7 = L.design(d, "accel", colour, harmonics=harmonics)
    _, _, _, chi5, _ = L.wls(A5, d["w"], d["sig"])
    p, _, cl, chi7, _ = L.wls(A7, d["w"], d["sig"], d["transit"])
    i = [n7.index("a_ra"), n7.index("a_dec")]
    return p[i], cl[np.ix_(i, i)], chi5 - chi7, chi5 / (len(d["w"]) - A5.shape[1])


def subset(d, m):
    return {k: (v[m] if isinstance(v, np.ndarray) else v) for k, v in d.items()}


def stats(a, C, k, u, a_pred, C_pred):
    Ck = C * k * k
    sp = math.sqrt(u @ Ck @ u)
    diff = a - a_pred
    return {"wald": float(a @ np.linalg.solve(Ck, a)), "z_proj": float(a @ u / sp), "sigma_proj": sp,
            "dist2_to_pred": float(diff @ np.linalg.solve(Ck + C_pred, diff))}


def decide(st, a_pred_tot):
    sens = a_pred_tot / st["sigma_proj"]
    detected = st["wald"] >= 9.21 or st["z_proj"] >= 2.5
    agrees = st["dist2_to_pred"] < 6.18
    tension_sigma = math.sqrt(st["dist2_to_pred"])
    if detected and agrees:
        verdict = "prediction_held"
    elif sens >= 3.0 and st["dist2_to_pred"] >= 11.83:  # 3 sigma in two dimensions
        verdict = "prediction_refuted_const_accel"
    elif sens < 2.0:
        verdict = "uninformative_below_gaia_sensitivity"
    else:
        verdict = "mildly_disfavored_inconclusive"
    return {"sensitivity": sens, "detected": bool(detected), "agrees_within_2sigma": bool(agrees),
            "tension_sigma_2d": tension_sigma, "verdict": verdict}


def main():
    edir, cdir, outp = sys.argv[1:4]
    pre = json.load(open(os.path.join(cdir, "prereg.json")))
    cat = next(csv.DictReader(open(os.path.join(cdir, "gaia_target.csv"))))
    rom = json.load(open(os.path.join(cdir, "roman_summary.json")))["frames"][0]
    m = rom["methods"][rom["best_method"]]
    d = L.load_epochs(path(edir, SID))
    colour = int(cat["astrometric_params"]) == 95
    t_R = rom["epoch_tcb_jyear"] - L.REF_EPOCH
    pf = (rom["target"]["pf_ra"], rom["target"]["pf_dec"])
    plx, pmra, pmdec = float(cat["parallax"]), float(cat["pmra"]), float(cat["pmdec"])
    off = np.array(m["target_offset_ra_dec_mas"])
    sig_R = float(np.mean(m["similar_flux"]["robust_scatter_ra_dec_mas"]))
    roman = {"t": t_R, "pf_ra": pf[0], "pf_dec": pf[1], "sig": sig_R,
             "pos_ra": pmra * t_R + plx * pf[0] + off[0], "pos_dec": pmdec * t_R + plx * pf[1] + off[1]}
    out = {"target": L.fit_source(d, colour, roman, PERIODS), "roman_point_used": {**roman, "offset_ra_dec_mas": off.tolist(),
           "frame": rom["file"], "method": rom["best_method"]}}
    tgt = out["target"]
    tgt["catalogue_check"] = {k: {"fit": tgt["single"]["params"][k], "catalogue": float(cat[k]), "catalogue_error": float(cat[k + "_error"])}
                              for k in ("parallax", "pmra", "pmdec")}
    tgt["catalogue_check"]["chi2"] = {"fit": tgt["single"]["chi2"], "catalogue": float(cat["astrometric_chi2_al"])}
    # the prediction, with the exact lever for this star's epochs
    Lm = L.exact_lever(d, colour, t_R)
    a_pre = np.array([pre["a_pred_mas_yr2"]["ra"], pre["a_pred_mas_yr2"]["dec"]])
    off_pre = np.array([pre["roman_offset_mas"]["ra"], pre["roman_offset_mas"]["dec"]])
    a_exact = np.linalg.solve(Lm, off_pre)
    a_mine = np.linalg.solve(Lm, off)
    Linv = np.linalg.inv(Lm)
    C_pred = Linv @ (np.eye(2) * sig_R ** 2) @ Linv.T
    out["prediction"] = {"pre_registered_a": a_pre.tolist(), "exact_lever_matrix_yr2": Lm.tolist(),
                         "a_from_pre_registered_offset_exact_lever": a_exact.tolist(),
                         "a_from_my_roman_offset_exact_lever": a_mine.tolist(), "cov_from_roman_error": C_pred.tolist()}
    # comparison white dwarfs
    ctrl, rows = [], list(csv.DictReader(open(os.path.join(cdir, "gaia_controls.csv"))))
    missing = 0
    for r in rows:
        p = path(edir, r["source_id"])
        if not os.path.exists(p):
            missing += 1
            continue
        dc = L.load_epochs(p)
        col = int(float(r["astrometric_params"])) == 95
        a, C, dchi, rchi = accel(dc, col)
        A5, n5 = L.design(dc, "single", col)
        p5, cov5, _, chi5, _ = L.wls(A5, dc["w"], dc["sig"])
        scan = []
        for P in PERIODS:
            Ao, _ = L.design(dc, "orbit", col, P)
            scan.append(chi5 - L.wls(Ao, dc["w"], dc["sig"])[3])
        ctrl.append({"sid": r["source_id"], "d": dc, "col": col, "a": a, "C": C, "dchi": dchi, "rchi": rchi,
                     "pm_dev": [(p5[n5.index("pmra")] - float(r["pmra"])) / float(r["pmra_error"]),
                                (p5[n5.index("pmdec")] - float(r["pmdec"])) / float(r["pmdec_error"])],
                     "orbit_max": max(scan) / max(1.0, rchi), "G": float(r["phot_g_mean_mag"]), "n": len(dc["w"])})
    z = np.concatenate([np.linalg.solve(np.linalg.cholesky(c["C"]), c["a"]) for c in ctrl])
    k_raw = float(1.4826 * np.median(np.abs(z - np.median(z))))
    k = max(1.0, k_raw)
    out["calibration"] = {"n_controls": len(ctrl), "controls_not_fetched": missing, "k_robust_spread_of_whitened_accel": k_raw,
                          "k_used": k, "plain_std_of_whitened_accel": float(z.std()),
                          "median_abs_pm_deviation_from_catalogue_sigma": float(np.median(np.abs([c["pm_dev"] for c in ctrl]))),
                          "controls_median_sigma_a_mas_yr2": float(np.median([math.sqrt(np.trace(c["C"]) / 2) for c in ctrl]))}
    aT, CT = np.array([tgt["accel"]["a_ra"], tgt["accel"]["a_dec"]]), np.array(tgt["accel"]["cov_clustered"])
    tests = {}
    for name, ap in (("pre_registered_a", a_pre), ("exact_lever_pre_registered_offset", a_exact), ("exact_lever_my_offset", a_mine)):
        u = ap / np.hypot(*ap)
        st = stats(aT, CT, k, u, ap, C_pred)
        st.update(decide(st, float(np.hypot(*ap))))
        # the same rule on every comparison star: how often does a star with no known acceleration pass?
        cs = [stats(c["a"], c["C"], k, u, ap, C_pred) for c in ctrl]
        dec = [decide(s_, float(np.hypot(*ap))) for s_ in cs]
        st["controls_passing_full_rule"] = int(sum(d_["verdict"] == "prediction_held" for d_ in dec))
        st["controls_detected_any_direction"] = int(sum(s_["wald"] >= 9.21 for s_ in cs))
        st["controls_wald_at_least_target"] = int(sum(s_["wald"] >= st["wald"] for s_ in cs))
        st["controls_zproj_at_least_target"] = int(sum(s_["z_proj"] >= st["z_proj"] for s_ in cs))
        # all directions: rotate the predicted direction in 5-degree steps for every comparison star
        n_rot = n_pass = n_z = 0
        for ang in np.radians(np.arange(0, 360, 5)):
            R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
            apr, ur = R @ ap, R @ u
            Cr = R @ C_pred @ R.T
            for c in ctrl:
                s_ = stats(c["a"], c["C"], k, ur, apr, Cr)
                n_rot += 1
                n_pass += decide(s_, float(np.hypot(*ap)))["verdict"] == "prediction_held"
                n_z += s_["z_proj"] >= st["z_proj"]
        st["rotated_trials"] = n_rot
        st["rotated_passing_full_rule"] = int(n_pass)
        st["rotated_zproj_at_least_target"] = int(n_z)
        tests[name] = st
    out["tests"] = tests
    # a bias shared by every star in this part of the sky would show up as a non-zero mean among comparison stars
    ca = np.array([c["a"] for c in ctrl]); ue = a_exact / np.hypot(*a_exact)
    out["common_mode"] = {"mean_a_ra_dec": ca.mean(0).tolist(), "standard_error": (ca.std(0) / math.sqrt(len(ca))).tolist(),
                          "mean_projection_on_predicted_direction": float((ca @ ue).mean()),
                          "standard_error_projection": float((ca @ ue).std() / math.sqrt(len(ca)))}
    out["n_controls"] = len(ctrl)
    # injection: add the predicted acceleration to every comparison star and apply the rule
    inj = {}
    for frac in (1.0, 0.5):
        ap = a_exact * frac
        u = a_exact / np.hypot(*a_exact)
        n_ok = 0
        for c in ctrl:
            dd = dict(c["d"]); dd["w"] = c["d"]["w"] + 0.5 * c["d"]["t"] ** 2 * (ap[0] * c["d"]["sin"] + ap[1] * c["d"]["cos"])
            a, C, _, _ = accel(dd, c["col"])
            n_ok += decide(stats(a, C, k, u, a_exact * frac, C_pred * frac ** 2), float(np.hypot(*ap)))["verdict"] == "prediction_held"
        inj[f"{frac:g}x_predicted"] = {"recovered": int(n_ok), "of": len(ctrl)}
    out["injection_recovery"] = inj
    out["orbit_scan"] = {"target_max_delta_chi2_scaled": tgt["orbit_scan"]["max_delta_chi2_scaled"], "target_best_period_yr": tgt["orbit_scan"]["best_period_yr"],
                         "controls_at_least_target": int(sum(c["orbit_max"] >= tgt["orbit_scan"]["max_delta_chi2_scaled"] for c in ctrl)),
                         "controls_median": float(np.median([c["orbit_max"] for c in ctrl])), "periods_yr": PERIODS.tolist()}
    # published accelerations
    pos = []
    for r in csv.DictReader(open(os.path.join(cdir, "gaia_positives.csv"))):
        p = path(edir, r["source_id"])
        if not os.path.exists(p):
            continue
        dp = L.load_epochs(p)
        a, C, dchi, rchi = accel(dp, int(float(r["gs_astrometric_params"])) == 95)
        ac = np.array([float(r["acceleration_ra"]), float(r["acceleration_dec"])])
        pos.append({"source_id": r["source_id"], "G": float(r["gs_phot_g_mean_mag"]), "published_a": ac.tolist(), "fitted_a": a.tolist(),
                    "fitted_err": np.sqrt(np.diag(C)).tolist(), "published_has_jerk_term": abs(float(r["derivative_acceleration_ra"] or "nan")) >= 0,
                    "wald": float(a @ np.linalg.solve(C * k * k, a)), "published_significance": float(r["significance"])})
    out["published_accelerations"] = {"n": len(pos), "n_detected_wald_9p21": int(sum(p_["wald"] >= 9.21 for p_ in pos)),
                                      "median_abs_difference_mas_yr2": float(np.median([np.hypot(*(np.array(p_["fitted_a"]) - np.array(p_["published_a"]))) for p_ in pos])) if pos else None,
                                      "stars": pos}
    # robustness of the target's acceleration
    rob = {}
    yr = np.floor(d["t"] + L.REF_EPOCH)
    rob["drop_one_year"] = {}
    for y in sorted(set(yr)):
        a, C, _, _ = accel(subset(d, yr != y), colour)
        rob["drop_one_year"][str(int(y))] = {"n_dropped": int((yr == y).sum()), "a": a.tolist(), "err": (np.sqrt(np.diag(C)) * k).tolist()}
    for f in (1, 2):
        a, C, _, _ = accel(subset(d, d["fov"] == f), colour)
        rob[f"field_of_view_{f}_only"] = {"n": int((d["fov"] == f).sum()), "a": a.tolist(), "err": (np.sqrt(np.diag(C)) * k).tolist()}
    ids = np.unique(d["transit"]); boots = []
    for _ in range(2000):
        pick = RNG.choice(ids, len(ids))
        mrows = np.concatenate([np.where(d["transit"] == g)[0] for g in pick])
        A7, n7 = L.design(subset(d, mrows), "accel", colour)
        p, *_ = L.wls(A7, d["w"][mrows], d["sig"][mrows])
        boots.append([p[n7.index("a_ra")], p[n7.index("a_dec")]])
    boots = np.array(boots); u = a_exact / np.hypot(*a_exact)
    rob["transit_bootstrap_2000"] = {"mean_a": boots.mean(0).tolist(), "std_a": boots.std(0).tolist(),
                                     "fraction_with_projection_not_positive": float(((boots @ u) <= 0).mean()),
                                     "projection_16_50_84": np.percentile(boots @ u, [16, 50, 84]).tolist()}
    aH, CH, dchiH, _ = accel(d, colour, harmonics=True)
    A5, _ = L.design(d, "single", colour); A5h, nh = L.design(d, "single", colour, harmonics=True)
    chi5 = L.wls(A5, d["w"], d["sig"])[3]; ph, _, clh, chi5h, _ = L.wls(A5h, d["w"], d["sig"], d["transit"])
    ih = [nh.index(x) for x in ("cos3psi", "sin3psi", "cos5psi", "sin5psi")]
    rob["blend_model_scan_harmonics"] = {"delta_chi2_harmonics_vs_single_4dof": chi5 - chi5h,
                                         "wald_harmonics_clustered_4dof": float(ph[ih] @ np.linalg.solve(clh[np.ix_(ih, ih)] * k * k, ph[ih])),
                                         "harmonic_amplitudes_mas": {"3": float(np.hypot(ph[ih[0]], ph[ih[1]])), "5": float(np.hypot(ph[ih[2]], ph[ih[3]]))},
                                         "accel_with_harmonics_in_model": aH.tolist(), "accel_err": (np.sqrt(np.diag(CH)) * k).tolist(),
                                         "accel_wald_with_harmonics": float(aH @ np.linalg.solve(CH * k * k, aH)), "accel_delta_chi2_raw_with_harmonics": dchiH}
    ch = []
    for c in ctrl:
        A5c, _ = L.design(c["d"], "single", c["col"]); A5hc, _ = L.design(c["d"], "single", c["col"], harmonics=True)
        ch.append(L.wls(A5c, c["d"]["w"], c["d"]["sig"])[3] - L.wls(A5hc, c["d"]["w"], c["d"]["sig"])[3])
    rob["blend_model_scan_harmonics"]["controls_with_delta_chi2_at_least_target"] = int(sum(x >= chi5 - chi5h for x in ch))
    rob["blend_model_scan_harmonics"]["controls_median_delta_chi2"] = float(np.median(ch))
    out["robustness"] = rob
    out["control_table"] = [{"source_id": c["sid"], "G": c["G"], "n_ccd": c["n"], "a_ra": float(c["a"][0]), "a_dec": float(c["a"][1]),
                             "err_ra": float(math.sqrt(c["C"][0, 0])), "err_dec": float(math.sqrt(c["C"][1, 1])),
                             "delta_chi2_raw": float(c["dchi"]), "red_chi2_single": float(c["rchi"])} for c in ctrl]
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({kk: out[kk] for kk in ("prediction", "calibration", "injection_recovery", "orbit_scan")}, indent=1))
    print("target accel", aT, np.sqrt(np.diag(CT)), "raw dchi2", tgt["accel"]["delta_chi2_raw"])
    for n_, t_ in tests.items():
        print(n_, json.dumps(t_))
    print("published:", {kk: vv for kk, vv in out["published_accelerations"].items() if kk != "stars"})
    print(json.dumps(rob, indent=1))
    print("roman joint:", json.dumps({kk: vv for kk, vv in tgt["roman"].items() if kk != "orbit_tension"}, indent=1))


if __name__ == "__main__":
    main()
