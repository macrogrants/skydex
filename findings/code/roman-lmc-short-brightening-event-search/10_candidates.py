#!/usr/bin/env python
"""Step 10 (LMC): verdict for every survivor of selection E in the real sample, by the vetting rules frozen in
cuts.json ("vetting": V1 to V9).  Mechanical: reads the selection output, the pixel vetting summary and the
catalogue matches, and writes one row per survivor with each test and the reason for the verdict.

  10_candidates.py lists      positions for the catalogue checks (xmatch_input.csv), vetting list, sample of the inverted control
  10_candidates.py verdict    candidates_table.csv, candidates.txt
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet")
CUTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuts.json")))
NVET = 60
POSCTL = dict(det="wfi04", date=1, sid=46793, ra=80.61218, dec=-69.34243)     # declared before unblinding (cuts.json, vetting.positive_control)


def name_of(r):
    return f"{r.det}_d{int(r.date)}_{int(r.sid)}"


def sep_arcsec(ra, dec, ra0, dec0):
    return np.hypot((np.asarray(ra, "f8") - ra0) * np.cos(np.radians(dec0)), np.asarray(dec, "f8") - dec0) * 3600.0


S = pd.read_csv(os.path.join(RES, "survivors_E_real.csv"))
S["name"] = [name_of(r) for r in S.itertuples()] if len(S) else []
S = S.sort_values("S_pos", ascending=False).reset_index(drop=True)
if sys.argv[1] == "lists":
    S.head(NVET).to_csv(os.path.join(RES, "vetlist_E.csv"), index=False)
    X = S[["name", "ra", "dec"]].copy()
    if not ((S.det == POSCTL["det"]) & (S.date == POSCTL["date"]) & (S.sid == POSCTL["sid"])).any():
        X = pd.concat([X, pd.DataFrame([dict(name="positive_control_" + name_of(pd.Series(POSCTL)), ra=POSCTL["ra"], dec=POSCTL["dec"])])], ignore_index=True)
    X.to_csv(os.path.join(RES, "xmatch_input.csv"), index=False)
    Lt = S.head(NVET)[["name", "det", "date", "sid", "i0", "tE", "u0", "hwhm", "peak_frac"]].rename(columns={"peak_frac": "amp_frac"})        # input of the latent-image test (V10)
    Lt.to_csv(os.path.join(RES, "latent_input.csv"), index=False)
    print(f"{len(S)} survivors; {min(len(S), NVET)} to pixel vetting; {len(X)} positions for the catalogue checks")
    # sample of the inverted control for the vetting (real symmetric dimmings: a positive control of the pixel tests with the
    # opposite sign): per date, the survivors at the 10th, 50th and 90th percentile of trigger S/N, widths under 2 h preferred
    I = pd.read_csv(os.path.join(RES, "survivors_D_inv.csv")); pick = []
    for d, g in I.groupby("date"):
        g = g[g.fwhm_h < 2.0] if (g.fwhm_h < 2.0).sum() >= 3 else g
        g = g.sort_values("S_neg").reset_index(drop=True)
        pick += [g.iloc[int(round(q * (len(g) - 1)))] for q in (0.1, 0.5, 0.9)] if len(g) >= 3 else [r for _, r in g.iterrows()]
    pd.DataFrame(pick).drop_duplicates(["det", "date", "sid"]).to_csv(os.path.join(RES, "vetlist_inv_sample.csv"), index=False)
    print(f"inverted control: {len(I)} survivors; {len(pick)} sampled for pixel vetting")
    sys.exit(0)

V = pd.read_csv(os.path.join(VET, "vet_summary_E.csv")) if os.path.exists(os.path.join(VET, "vet_summary_E.csv")) else pd.DataFrame(columns=["det", "date", "sid"])
T = S.merge(V.drop(columns=[c for c in ("ra", "dec", "mag", "label", "kind") if c in V]), on=["det", "date", "sid"], how="left", suffixes=("", "_vet"))
# V8 the other date
def v8(r):
    if not np.isfinite(r.get("other_mag", np.nan)): return "no data (not catalogued on the other date or off its detectors)"
    bad = []
    if max(r.other_S_pos, r.other_S_neg) >= 8: bad.append(f"other-date symmetric pre-trigger S {max(r.other_S_pos, r.other_S_neg):.1f}")
    if abs(r.other_dmag) > 0.2: bad.append(f"magnitude differs by {r.other_dmag:+.2f}")
    return "ok" if not bad else "FAIL: " + "; ".join(bad)
T["V8_other_date"] = [v8(r) for _, r in T.iterrows()]
# V9 catalogued variables within 1 arcsec
og = pd.read_csv(os.path.join(ROOT, "work", "lmc", "ext", "ogle_lmc_field.csv"))
rv = pd.read_csv(os.path.join(ROOT, "work", "lmcvar", "catalogue", "positions.csv"))
xs = pd.read_csv(os.path.join(RES, "xmatch_summary.csv")).set_index("name") if os.path.exists(os.path.join(RES, "xmatch_summary.csv")) else None
XCOLS = ["VSX", "GaiaDR3_vclass", "GaiaDR3_varisum", "MACHO_var", "EROS2_periodic"]
def v9(r):
    hits = []; notchk = []
    s = sep_arcsec(og.ra, og.dec, r.ra, r.dec); k = np.where(s < 1.0)[0]
    hits += [f"{og.ogle_id[i]} ({og.cls[i]}, {s[i]:.2f} arcsec)" for i in k]
    s = sep_arcsec(rv.ra, rv.dec, r.ra, r.dec); k = np.where(s < 1.0)[0]
    hits += [f"Roman LMC variable candidate class {rv.cls[i]} ({s[i]:.2f} arcsec)" for i in k]
    if xs is None or r["name"] not in xs.index: notchk.append("VizieR catalogues")
    else:
        for c in XCOLS:
            v = str(xs.loc[r["name"], c]) if c in xs.columns else "NOT CHECKED"
            if v.startswith("NOT CHECKED") or v.startswith("FAILED"): notchk.append(c)
            elif not v.startswith("no match"): hits.append(f"{c}: {v[:80]}")
    return ("FAIL: " + "; ".join(hits)) if hits else ("ok" + (f" (not checked: {', '.join(notchk)})" if notchk else ""))
T["V9_known_variable"] = [v9(r) for _, r in T.iterrows()]
# V10 latent image of a saturated star (added 2026-12-12 after the freeze, see cuts.json history)
lf = os.path.join(RES, "latent_E.csv")
if os.path.exists(lf):
    LT = pd.read_csv(lf)[["det", "date", "sid", "verdict", "reach_pix", "nearest_bright_pix", "nearest_bright_ab", "latent_bound_nJy", "limit_nJy", "min_dist_saturated_pixel_pix", "window_first"]]
    T = T.merge(LT.rename(columns={"verdict": "V10_latent", "reach_pix": "latent_reach_pix", "nearest_bright_pix": "latent_nearest_bright_pix", "nearest_bright_ab": "latent_nearest_bright_ab",
                                   "limit_nJy": "latent_limit_nJy", "min_dist_saturated_pixel_pix": "latent_min_dist_saturated_pixel_pix", "window_first": "latent_window_first"}), on=["det", "date", "sid"], how="left")
    T["V10_latent"] = T.V10_latent.fillna("not tested")
else:
    T["V10_latent"] = "not tested"
# V6 amendment of 2026-12-12 (cuts.json vetting.V6_amendment): catalogue-centroid re-test of survivors failing only the half-shift part
vf = os.path.join(RES, "v6_check_E.csv")
if os.path.exists(vf):
    V6 = pd.read_csv(vf)[["det", "date", "sid", "V6_amended", "V6_note", "half_shift_pix", "half_shift_percentile", "predicted_catalogue_shift_pix", "cat_dx_shift", "cat_dx_err", "cat_dy_shift", "cat_dy_err"]]
    T = T.merge(V6.rename(columns={"half_shift_pix": "v6_half_shift_pix", "half_shift_percentile": "v6_half_shift_percentile"}), on=["det", "date", "sid"], how="left")
else:
    T["V6_amended"] = T["V6_not_mover"] if "V6_not_mover" in T else np.nan; T["V6_note"] = "amended test not run"
TESTS = [("V1_centroid_ok", "V1 centroid"), ("V2_neighbours_ok", "V2 neighbour"), ("V3_flags_ok", "V3 flags"), ("V4_pixel_confirms", "V4 pixels"), ("V4b_on_star", "V4b on star"),
         ("V6_not_mover", "V6 mover"), ("V7_not_fixed_pixel", "V7 fixed pixel")]
def verdict(r, v6="V6_amended"):
    if "V4_pixel_confirms" not in r or pd.isna(r.get("V4_pixel_confirms")):
        return "not vetted" + (f" ({r['error']})" if isinstance(r.get("error"), str) else ""), ""
    tests = [(v6 if col == "V6_not_mover" else col, lab) for col, lab in TESTS]
    fails = [lab for col, lab in tests if col in r and (r[col] is False or str(r[col]) == "False")]
    und = [lab for col, lab in tests if col in r and (pd.isna(r[col]) or str(r[col]) == "None")]
    if str(r.V8_other_date).startswith("FAIL"): fails.append("V8 other date")
    if str(r.V9_known_variable).startswith("FAIL"): fails.append("V9 known variable")
    if str(r.V10_latent).startswith("latent NOT excluded"): fails.append("V10 latent image")
    if not str(r.V10_latent).startswith("latent"): und.append("V10 latent image")
    if fails: return "rejected", "; ".join(fails) + (f" (undetermined: {', '.join(und)})" if und else "")
    if und: return "undetermined", ", ".join(und)
    return "candidate", ""
vd = [verdict(r) for _, r in T.iterrows()]
T["verdict"] = [v[0] for v in vd]; T["failed_tests"] = [v[1] for v in vd]
vd = [verdict(r, "V6_not_mover") for _, r in T.iterrows()]
T["verdict_rules_as_frozen"] = [v[0] for v in vd]; T["failed_tests_rules_as_frozen"] = [v[1] for v in vd]
T["is_positive_control"] = (T.det == POSCTL["det"]) & (T.date == POSCTL["date"]) & (T.sid == POSCTL["sid"])
keep = ["name", "det", "date", "sid", "ra", "dec", "mag", "nn", "S_pos", "a", "peak_frac", "fwhm_h", "t0_h", "tE", "u0", "dchi2", "ap_ratio", "verdict", "failed_tests", "verdict_rules_as_frozen", "failed_tests_rules_as_frozen", "is_positive_control",
        "V1_centroid_ok", "V2_neighbours_ok", "V3_flags_ok", "V4_pixel_confirms", "V4b_on_star", "V6_not_mover", "V6_amended", "V6_note", "half_shift_pix", "half_shift_percentile", "mover_best_snr", "mover_flux_ratio", "predicted_catalogue_shift_pix", "cat_dx_shift", "cat_dx_err", "cat_dy_shift", "cat_dy_err",
        "V7_not_fixed_pixel", "V8_other_date", "V9_known_variable", "V10_latent",
        "latent_reach_pix", "latent_nearest_bright_pix", "latent_nearest_bright_ab", "latent_bound_nJy", "latent_limit_nJy", "latent_min_dist_saturated_pixel_pix", "latent_window_first",
        "dF_psf_nJy", "dF_ap02_nJy", "dF_ap04_nJy", "dF_pixap_nJy", "e_dF_pixap", "dF_diff_nJy", "e_dF_diff", "diff_offset_pix", "diff_peakfrac", "star_peakfrac", "detframe_peakfrac",
        "star_motion_in_event_pix", "n_exposures_fetched", "other_det", "other_sid", "other_dmag", "other_S_pos", "other_S_neg", "mjd_centre"]
T = T[[c for c in keep if c in T.columns]]
T.to_csv(os.path.join(RES, "candidates_table.csv"), index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 90)
out = [f"survivors of selection E in the real sample: {len(T)}", "verdicts: " + json.dumps(T.verdict.value_counts().to_dict()),
       "positive control (wfi04 date B star 46793) among the survivors: " + str(bool(T.is_positive_control.any())), "",
       T[[c for c in ("name", "mag", "nn", "S_pos", "peak_frac", "fwhm_h", "t0_h", "verdict", "failed_tests", "verdict_rules_as_frozen", "failed_tests_rules_as_frozen") if c in T]].round(3).to_string(index=False), "",
       T[[c for c in ("name", "V8_other_date", "V9_known_variable", "V10_latent") if c in T]].to_string(index=False)]
open(os.path.join(RES, "candidates.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out))
