"""Turn the per-star Roman measurements (roman_measure.py output) into the numbers quoted in the entry.

Per frame and per centroid method: the target's offset, the scatter of comparison stars (all, and those within a
factor of two of the target's flux), how many comparison stars are offset as much as the target, and the tests of
ordinary explanations:
  epoch error      offsets against proper motion: a wrong epoch shifts every star along its own motion
  parallax error   offsets against the parallax displacement
  colour effect    offsets against Gaia BP-RP colour (the target is bluer than most field stars)
  local distortion the offset recomputed against the 30 nearest comparison stars only
  image shape      the target's fitted width, ellipticity and fit quality among similar-flux stars
Also writes one small CSV per frame with every measured star.

Usage: python roman_summary.py <roman_measure_full.json> <out.json> <csv dir>
"""
import csv, json, math, os, sys
import numpy as np

KEEP = ["source_id", "G", "bp_rp", "pmra", "pmdec", "parallax", "ruwe", "prop_err_mas", "isolated", "xg", "yg", "flux",
        "sx", "sy", "ell", "chi2r", "chi2r_e", "off_ra_g", "off_dec_g", "off_ra_w", "off_dec_w", "off_ra_e", "off_dec_e",
        "loc_ra_g", "loc_dec_g", "in_fit_g", "in_fit_e"]


def rob(v):
    v = np.asarray(v, float)
    return float(1.4826 * np.median(np.abs(v - np.median(v))))


def slope(x, y):
    """Least-squares slope through the origin-centred data, with its standard error."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    x = x - x.mean(); y = y - y.mean()
    b = float((x * y).sum() / (x * x).sum())
    e = float(math.sqrt(((y - b * x) ** 2).sum() / (len(x) - 2) / (x * x).sum()))
    return b, e


def frame_summary(fr):
    t = fr["target"]
    out = {"file": fr["file"], "detector": fr["detector"], "mid_time_utc": fr["mid_time_utc"],
           "epoch_tcb_jyear": fr["epoch_tcb_jyear"], "n_measured": fr["n_measured"], "fit": fr["fit"],
           "best_method": fr["best_method"], "target_predicted_pixel": fr["target_predicted_pixel"]}
    stars = fr["stars"]
    out["frame_median_width_px"] = [float(np.median([s["sx"] for s in stars if s["in_fit_g"]])),
                                    float(np.median([s["sy"] for s in stars if s["in_fit_g"]]))]
    out["frame_median_ellipticity"] = float(np.median([s["ell"] for s in stars if s["in_fit_g"]]))
    if t is None:
        out["target"] = None
        out["note"] = "target not measured by the standard routine (bad pixels in its central 3x3); see roman_masked_frame.json"
        return out
    out["target"] = {k: t[k] for k in ("xg", "yg", "flux", "peak", "noise", "sx", "sy", "ell", "chi2r", "chi2r_e", "G", "bp_rp",
                                       "pmra", "pmdec", "prop_err_mas", "pf_ra", "pf_dec", "jump_core")}
    out["methods"] = {}
    for m in ("g", "w", "e"):
        comp = [s for s in stars if s[f"in_fit_{m}"]]
        sim = [s for s in comp if 0.5 * t["flux"] < s["flux"] < 2 * t["flux"]]
        tr, td = t[f"off_ra_{m}"], t[f"off_dec_{m}"]
        tot = math.hypot(tr, td)
        res = {"target_offset_ra_dec_mas": [tr, td], "target_offset_total_mas": tot,
               "target_offset_pa_deg": math.degrees(math.atan2(tr, td)) % 360,
               "target_offset_local30_ra_dec_mas": [t[f"loc_ra_{m}"], t[f"loc_dec_{m}"]]}
        for name, grp in (("all_comparison", comp), ("similar_flux", sim)):
            r = np.array([[s[f"off_ra_{m}"], s[f"off_dec_{m}"]] for s in grp])
            n_ge = int((np.hypot(r[:, 0], r[:, 1]) >= tot).sum())
            sig = 0.5 * (rob(r[:, 0]) + rob(r[:, 1]))
            res[name] = {"n": len(grp), "robust_scatter_ra_dec_mas": [rob(r[:, 0]), rob(r[:, 1])],
                         "rms_ra_dec_mas": [float(r[:, 0].std()), float(r[:, 1].std())],
                         "n_with_offset_at_least_target": n_ge, "fraction": n_ge / len(grp),
                         "target_offset_over_scatter": tot / sig,
                         "median_gaia_propagation_err_mas": float(np.median([s["prop_err_mas"] for s in grp]))}
        # ordinary explanations, from comparison stars only
        pm = np.array([[s["pmra"], s["pmdec"]] for s in comp]); off = np.array([[s[f"off_ra_{m}"], s[f"off_dec_{m}"]] for s in comp])
        dt_b, dt_e = slope(np.r_[pm[:, 0], pm[:, 1]], np.r_[off[:, 0], off[:, 1]])
        tpm = np.array([t["pmra"], t["pmdec"]])
        res["epoch_test"] = {"fitted_epoch_error_yr": dt_b, "err_yr": dt_e,
                             "epoch_error_needed_for_target_along_pm_yr": float(np.dot([tr, td], tpm) / np.dot(tpm, tpm)),
                             "target_offset_along_pm_mas": float(np.dot([tr, td], tpm) / np.hypot(*tpm)),
                             "target_offset_across_pm_mas": float((tr * tpm[1] - td * tpm[0]) / np.hypot(*tpm)),
                             "target_offset_if_fitted_epoch_error_applied_mas": (np.array([tr, td]) - dt_b * tpm).tolist()}
        px = [s for s in comp if s["parallax"] > 1.0]
        if len(px) > 10:
            shift = np.r_[[s["parallax"] * s["pf_ra"] for s in px], [s["parallax"] * s["pf_dec"] for s in px]]
            o = np.r_[[s[f"off_ra_{m}"] for s in px], [s[f"off_dec_{m}"] for s in px]]
            b, e = slope(shift, o)
            res["parallax_test"] = {"n": len(px), "fitted_fractional_parallax_error": b, "err": e,
                                    "target_parallax_shift_ra_dec_mas": [t["parallax"] * t["pf_ra"], t["parallax"] * t["pf_dec"]]}
        col = [s for s in comp if s["bp_rp"] == s["bp_rp"]]
        c = np.array([s["bp_rp"] for s in col])
        res["colour_test"] = {}
        for ax in ("ra", "dec"):
            b, e = slope(c, [s[f"off_{ax}_{m}"] for s in col])
            res["colour_test"][f"slope_{ax}_mas_per_mag"] = [b, e]
            res["colour_test"][f"predicted_shift_at_target_colour_{ax}_mas"] = b * (t["bp_rp"] - float(c.mean()))
        blue = [s for s in col if s["bp_rp"] < 0.9]
        res["colour_test"]["blue_stars_bp_rp_below_0.9"] = {
            "n": len(blue), "mean_offset_ra_dec_mas": [float(np.mean([s[f"off_ra_{m}"] for s in blue])), float(np.mean([s[f"off_dec_{m}"] for s in blue]))] if blue else None,
            "max_offset_mas": float(max(math.hypot(s[f"off_ra_{m}"], s[f"off_dec_{m}"]) for s in blue)) if blue else None}
        fast = [s for s in comp if math.hypot(s["pmra"], s["pmdec"]) > 30]
        res["fast_movers_over_30_mas_yr"] = [{"source_id": s["source_id"], "pm_mas_yr": round(math.hypot(s["pmra"], s["pmdec"]), 1), "G": round(s["G"], 2),
                                              "offset_ra_dec_mas": [s[f"off_ra_{m}"], s[f"off_dec_{m}"]]} for s in fast]
        out["methods"][m] = res
    sim = [s for s in stars if s["in_fit_g"] and 0.5 * t["flux"] < s["flux"] < 2 * t["flux"]]
    pct = lambda key, val: float(np.mean([s[key] <= val for s in sim if key in s]))
    out["shape"] = {"n_similar_flux": len(sim),
                    "target_width_px": [t["sx"], t["sy"]], "fraction_of_similar_stars_narrower_or_equal": pct("sx", t["sx"]),
                    "target_ellipticity": t["ell"], "fraction_with_ellipticity_at_most_target": pct("ell", t["ell"]),
                    "target_epsf_chi2r": t.get("chi2r_e"), "fraction_with_epsf_chi2r_at_most_target": pct("chi2r_e", t.get("chi2r_e", float("nan"))),
                    "fraction_of_all_comparison_stars_with_jump_flag_in_core": float(np.mean([s["jump_core"] for s in stars if s["in_fit_g"]]))}
    return out


def main():
    full, outp, cdir = sys.argv[1], sys.argv[2], sys.argv[3]
    frames = json.load(open(full))
    os.makedirs(cdir, exist_ok=True)
    res = []
    for fr in frames:
        res.append(frame_summary(fr))
        name = os.path.join(cdir, "roman_stars_" + fr["file"].replace("_cal.asdf", "") + ".csv")
        with open(name, "w", newline="") as f:
            w = csv.writer(f); w.writerow(KEEP)
            for s in fr["stars"]:
                w.writerow([s.get(k, "") for k in KEEP])
    json.dump({"frames": res}, open(outp, "w"), indent=1)
    for r in res:
        print(r["file"], r["best_method"], r["frame_median_width_px"])
        if r["target"] is None:
            continue
        for m, v in r["methods"].items():
            print(" ", m, "offset", np.round(v["target_offset_ra_dec_mas"], 1), "local", np.round(v["target_offset_local30_ra_dec_mas"], 1),
                  "| similar-flux n", v["similar_flux"]["n"], "scatter", np.round(v["similar_flux"]["robust_scatter_ra_dec_mas"], 1),
                  "frac>=", v["similar_flux"]["n_with_offset_at_least_target"], "/", v["similar_flux"]["n"],
                  "| all", v["all_comparison"]["n_with_offset_at_least_target"], "/", v["all_comparison"]["n"],
                  "| dt", round(v["epoch_test"]["fitted_epoch_error_yr"], 3), "+-", round(v["epoch_test"]["err_yr"], 3),
                  "| colour slope", np.round(v["colour_test"]["slope_ra_mas_per_mag"], 2), np.round(v["colour_test"]["slope_dec_mas_per_mag"], 2))
        print("  shape", r["shape"])


if __name__ == "__main__":
    main()
