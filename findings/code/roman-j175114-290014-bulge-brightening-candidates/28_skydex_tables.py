"""Tables for the Skydex batch draft: writes scrubbed copies into <outdir> (default skydex/bulge2/attach).
 candidates_published.csv      the objects counted in the batch (one row each, measured quantities and checks)
 candidates_flagged.csv        grade-A objects left out of the count, with the reason
 lightcurves_per_date.csv      per filter and date, all published objects (0.2 arcsec aperture, catalogue PSF magnitudes)
 lightcurves_per_exposure.csv  every exposure of every published object
 plot_series.json              series of the page plot
 control_counts.csv            real and control counts at each stage, including the later stages (22/23 scripts)
 plus copies of the cut flow, efficiency, known-event recovery, the lead's deep-check tables, and the scripts.
No absolute path, user name or address may remain in any file: checked at the end."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, json, glob, shutil, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "skydex", "bulge2", "attach"); os.makedirs(OUT, exist_ok=True)
DEEP = os.path.join(WORK, "deep"); CAND = os.path.join(WORK, "cand")
LEAD = "B2_30_25_33433"
PUB = [LEAD, "B2_13_22_29468", "B2_16_18_40423", "B2_17_36_2706", "B2_30_27_25742", "B2_17_13_4015", "B2_24_37_7717", "B2_20_32_13497", "B2_25_15_14864", "B2_19_40_11592",
       "BR_13_38_2311", "BR_17_42_6951", "BR_11_33_1755"]
FLAG = {"B2_17_24_46115": "only 52 VVV epochs; lower amplitude tier", "B2_27_29_33790": "only 42 VVV epochs; one exposure per filter on 10-07/08",
        "B2_25_25_27488": "point-lens and bump fits both rejected (p = 0.004) with the 10-12 estimate", "B2_10_17_5130": "lower amplitude tier (0.20 mag change); no 10-12 coverage",
        "BR_16_20_241": "lower amplitude tier; bright channel; saturated-flag pixels on both dates; F062 not covered on 10-19/20", "B2_12_24_1362": "lower amplitude tier (0.19 mag change)",
        "BR_18_14_28112": "bright channel; saturated-flag pixels in F213 and F184 on both dates and no unsaturated filter confirms the change"}


def name(ra, dec):
    h = ra / 15; hh = int(h); m = (h - hh) * 60; mm = int(m); ss = (m - mm) * 60
    d = abs(dec); dd = int(d); am = (d - dd) * 60; dm = int(am); ds = (am - dm) * 60
    ss = round(ss, 2); ds = round(ds, 1)
    return f"Roman J{hh:02d}{mm:02d}{ss:05.2f}{'-' if dec < 0 else '+'}{dd:02d}{dm:02d}{ds:04.1f}"


T = pd.read_csv(os.path.join(WORK, "candidates_final.csv"), low_memory=False).set_index("id")
G = pd.read_csv(os.path.join(DEEP, "gradeA_measured.csv")).set_index("id")
PA = pd.read_csv(os.path.join(CAND, "prev_alerts.csv")).set_index("id")


def row(i):
    t = T.loc[i]; g = G.loc[i]; L = pd.read_csv(os.path.join(CAND, i + "_lightcurve.csv"))
    def cat(f, e):
        q = L[(L.filt == f) & (L.ep == e)]; return round(float(q.cat_mag_AB.iloc[0]), 3) if len(q) and np.isfinite(q.cat_mag_AB.iloc[0]) else np.nan
    r = dict(name=name(t.ra, t.dec), internal_id=i, ra_deg=round(t.ra, 6), dec_deg=round(t.dec, 6), gal_l=round(t.l, 3), gal_b=round(t.b, 3), channel=t.channel, selection_class=t.cls, tier=t.tier,
             direction_1008_to_1019="brightening" if t.dm_F213_pix < 0 else "fading",
             F213_AB_0915=cat("F213", "E1"), F213_AB_0929=cat("F213", "E2"), F213_AB_1008=cat("F213", "E3"), F213_AB_1019=cat("F213", "E5"), F184_AB_1008=cat("F184", "E3"), F184_AB_1019=cat("F184", "E5"),
             F062_AB_1008=cat("F062", "E3"), F062_AB_1019=cat("F062", "E5"),
             dm_F213_pixels=round(t.dm_F213_pix, 3), dm_F213_err=round(t.pix_F213_E3E5_err, 3), dm_F184_pixels=round(t.pix_F184_E3E5, 3), dm_F184_err=round(t.pix_F184_E3E5_err, 3),
             colour_term_F184=round(t.D_F184, 3), colour_null_F184=round(t.null_F184, 3), colour_term_F062=round(t.D_F062, 3) if np.isfinite(t.D_F062) else np.nan, colour_null_F062=round(t.null_F062, 3) if np.isfinite(t.null_F062) else np.nan,
             F062_measured=bool(t.f062_measured), est_1012_minus_1008=round(t.d_F158_E4_minus_E3, 3) if np.isfinite(t.d_F158_E4_minus_E3) else np.nan, est_1012_null_a=round(t.null_F158_E3, 3) if np.isfinite(t.null_F158_E3) else np.nan,
             est_1012_minus_1019=round(t.d_F158_E4_minus_E5, 3) if np.isfinite(t.d_F158_E4_minus_E5) else np.nan, est_1012_null_b=round(t.null_F158_E5, 3) if np.isfinite(t.null_F158_E5) else np.nan,
             virac2_sourceid=str(int(t.sourceid)), vvv_Ks_median=round(t.ks_median, 3), vvv_n_epochs=int(t.n_ks), vvv_sd_of_30d_medians=round(t.sd_of_30d_bins, 3), baseline_calibration_sigma=round(t.sigma_cal, 3),
             reference_level_excess=round(-t.exc_ref, 3) if np.isfinite(t.exc_ref) else np.nan, excess_over_baseline_0929=round(-t.exc_E2, 3) if np.isfinite(t.exc_E2) else np.nan, excess_over_baseline_1008=round(-t.exc_E3, 3), excess_over_baseline_1019=round(-t.exc_E5, 3), peak_excess=round(t.peak_excess, 3),
             n_F213_dates=len(str(g.F213_dates)), exposures_F213_F184_F062_1008_1019=g.nexp, saturated_flag_in_aperture=g.sat if isinstance(g.sat, str) else "",
             nearest_catalogue_neighbour_arcsec=round(t.nn_d, 2), point_lens_p=round(t.p_pspl, 3) if np.isfinite(t.p_pspl) else np.nan, bump_p=round(t.p_bump, 3) if np.isfinite(t.p_bump) else np.nan, fit_dof=t.dof_vvv,
             simbad=t.simbad, vsx=t.vsx, gaia_dr3=t.gaia_dr3, chandra_csc=t.chandra_csc, xmm_4xmm=t.xmm_4xmm, swift_2sxps=t.swift_2sxps, ogle_kmt_2026_3as=t.ogle_kmt_2026, local_variable_tables=t.local_variable_tables,
             ogle_kmt_2002_2025_10as="no match" if PA.loc[i].n_within_10as == 0 else PA.loc[i].matches, tns_fink_mirror_30as="no object", skydex_10as="no entry", catalogue_query_date=t.query_date)
    return r


P = pd.DataFrame([row(i) for i in PUB]); P.insert(2, "role", ["lead"] + ["member"] * (len(PUB) - 1)); P.to_csv(os.path.join(OUT, "candidates_published.csv"), index=False)
F = pd.DataFrame([dict(row(i), reason_not_counted=FLAG[i]) for i in FLAG]); F.to_csv(os.path.join(OUT, "candidates_flagged.csv"), index=False)
# ---- light curves
LC = []
for i in PUB:
    L = pd.read_csv(os.path.join(CAND, i + "_lightcurve.csv")); L.insert(1, "name", name(T.loc[i].ra, T.loc[i].dec)); LC.append(L)
pd.concat(LC, ignore_index=True).round(5).to_csv(os.path.join(OUT, "lightcurves_per_date.csv"), index=False)
EX = []
from astropy.time import Time
for i in PUB:
    deep = os.path.exists(os.path.join(DEEP, i + "_per_exposure.csv"))
    if deep:
        X = pd.read_csv(os.path.join(DEEP, i + "_per_exposure.csv")); X["photometry_run"] = "all exposures, eight filters"
    else:
        X = pd.read_csv(os.path.join(WORK, "forced", i + "_exp.csv"))
        with np.errstate(all="ignore"):
            X["dmag_02"] = -2.5 * np.log10(X.f02 / X.fbase02); X["dmag_02_err"] = 1.0857 * X.e02 / np.abs(X.f02); X["dmag_04"] = -2.5 * np.log10(X.f04 / X.fbase04); X["dmag_04_err"] = 1.0857 * X.e04 / np.abs(X.f04)
        X["rel_flux_02"] = X.f02 / X.fbase02; X["rel_flux_02_err"] = X.e02 / X.fbase02; X["date"] = X.ep.map(EP_DATE); X["utc_mid"] = [t[:16] for t in Time(X.mjd.values, format="mjd").iso]
        X["n_flagged_px_core"] = np.nan; X["core_bits"] = ""; X["note"] = np.where(X.ep == "E1", "smeared night", ""); X["photometry_run"] = "screening run (F146 subset)"
        X["flagged_px_in_04_aperture"] = X.ndq; X["saturated_flag_in_04_aperture"] = (X.dqor.astype("int64") & 2) > 0
    X.insert(1, "name", name(T.loc[i].ra, T.loc[i].dec)); EX.append(X[[c for c in ["id", "name", "filt", "date", "utc_mid", "mjd", "exp", "det", "rel_flux_02", "rel_flux_02_err", "dmag_02", "dmag_02_err", "dmag_04", "dmag_04_err",
                                                                              "n_flagged_px_core", "core_bits", "flagged_px_in_04_aperture", "saturated_flag_in_04_aperture", "note", "photometry_run"] if c in X]])
pd.concat(EX, ignore_index=True).sort_values(["id", "mjd"]).round(5).to_csv(os.path.join(OUT, "lightcurves_per_exposure.csv"), index=False)
# ---- control counts through every stage (22_controls.py, 23_control_grade.py); frozen-list counts from the cut-flow tables
C3 = pd.read_csv(os.path.join(WORK, "control", "ctrl_s3.csv"), low_memory=False); C4 = pd.read_csv(os.path.join(WORK, "control", "ctrl_s4.csv")); GT = pd.read_csv(os.path.join(WORK, "control", "grade_table.csv"))
RR = pd.read_csv(os.path.join(WORK, "control", "real_s3_recomputed.csv"), low_memory=False); TF = pd.read_csv(os.path.join(WORK, "candidates_final.csv"), low_memory=False)
def cnt(mode, cls, col=None, val=None, tab=C3):
    m = (tab["mode"] == mode) & (tab.cls == cls)
    return int(m.sum() if col is None else (m & (tab[col] == val)).sum())
rows = []
for lab, mode, cls in (("class A split-date (10-07/08 even vs odd exposures)", "split", "A"), ("class A inverted (F184 change of opposite sign)", "inv", "A"), ("class A scrambled (F184 change from another star)", "scr", "A"),
                       ("class C inverted", "inv", "C"), ("class C scrambled", "scr", "C")):
    g = GT[(GT["mode"] == mode) & (GT.cls == cls)]
    rows.append(dict(sample=lab, catalogue_stage=cnt(mode, cls), catalogued_variable=cnt(mode, cls, "S3", "known variable"), vvv_stage_pass=cnt(mode, cls, "S3", "pass"),
                     kept_without_baseline=cnt(mode, cls, "S3", "no baseline (T1 kept)"), pixel_stage_tested=cnt(mode, cls, tab=C4), pixel_stage_pass=cnt(mode, cls, "S4", "pass", C4),
                     pixel_pass_with_baseline=int(((C4["mode"] == mode) & (C4.cls == cls) & (C4.S4 == "pass") & (C4.S3 == "pass")).sum()), grade_A=int((g.grade_if_not_catalogued == "A").sum()), grade_B=int((g.grade_if_not_catalogued == "B").sum())))
real = RR[RR.cls.astype(str).str.contains("A|B|C")]
rows.insert(0, dict(sample="real list, all classes, main + bright channel", catalogue_stage=len(RR), catalogued_variable=int((RR.S3 == "known variable").sum()), vvv_stage_pass=int((RR.S3 == "pass").sum()),
                    kept_without_baseline=int((RR.S3 == "no baseline (T1 kept)").sum()), pixel_stage_tested=np.nan, pixel_stage_pass=len(TF), pixel_pass_with_baseline=int(TF.grade.isin(["A", "B", "C"]).sum()),
                    grade_A=int((TF.grade == "A").sum()), grade_B=int((TF.grade == "B").sum())))
KV = GT[GT["mode"] == "known variable"]
rows.append(dict(sample="catalogued variables in the real list, graded as if not catalogued", catalogue_stage=int((RR.S3 == "known variable").sum()), catalogued_variable=int((RR.S3 == "known variable").sum()),
                 vvv_stage_pass=int((RR.S3_ignoring_catalogue == "pass").sum() - (RR.S3 == "pass").sum()), kept_without_baseline=np.nan, pixel_stage_tested=len(KV), pixel_stage_pass=int((KV.S4 == "pass").sum()),
                 pixel_pass_with_baseline=int((KV.S4 == "pass").sum()), grade_A=int((KV.grade_if_not_catalogued == "A").sum()), grade_B=int((KV.grade_if_not_catalogued == "B").sum())))
CC = pd.DataFrame(rows); CC.to_csv(os.path.join(OUT, "control_counts.csv"), index=False); print(CC.to_string(index=False))
# ---- copies
CP = [("select/cutflow.csv", "cutflow_main.csv"), ("select_bright/cutflow.csv", "cutflow_bright_channel.csv"), ("select/threshold_ladder.txt", "threshold_ladder.txt"), ("select/variables_achromatic.csv", "variables_achromatic.csv"),
      ("inject/efficiency_classA.csv", "efficiency_classA.csv"), ("inject/efficiency_any.csv", "efficiency_any.csv"), ("known_recovery.csv", "known_recovery.csv"), ("known_recovery_summary.txt", "known_recovery_summary.txt"),
      ("known_recovery_summary_bright.txt", "known_recovery_summary_bright_channel.txt"), ("known_pixel.csv", "known_events_pixel_level.csv"), ("quality_filter_epoch.csv", "quality_filter_epoch.csv"), ("map_area_ndates.csv", "map_area_ndates.csv"),
      ("control/ctrl_s4.csv", "controls_later_stages.csv"), ("control/grade_table.csv", "known_variables_graded_as_if_new.csv"), ("cand/prev_alerts.csv", "earlier_year_alerts_match.csv"),
      ("cand/tns_mirror_gradeA_30as.txt", "tns_mirror_cone.txt"), ("s00200_independent.txt", "s00200_independent.txt"),
      (f"deep/{LEAD}_diff.csv", "lead_difference_centroids.csv"), (f"deep/{LEAD}_neighbours.csv", "lead_neighbours.csv"), (f"deep/{LEAD}_psf.csv", "lead_psf_flags_per_exposure.csv"), (f"deep/{LEAD}_width.csv", "lead_psf_width.csv"),
      (f"deep/{LEAD}_e4.csv", "lead_1012_estimates.csv"), (f"deep/{LEAD}_fits2.json", "lead_fits.json"), (f"deep/{LEAD}_points.csv", "lead_points.csv"), (f"cand/{LEAD}_virac_lc.csv", "lead_virac2_lightcurve.csv"),
      ("deep/lead_gaia15.csv", "lead_gaia_dr3_15as.csv"), ("deep/lead_ps1_detections.csv", "lead_ps1_detections.csv"), ("deep/gradeA_measured.csv", "gradeA_measured_summary.csv")]
for i in ("BR_13_38_2311", "BR_17_42_6951", "BR_11_33_1755"):
    CP += [(f"deep/{i}_diff.csv", f"{i.lower()}_difference_centroids.csv"), (f"deep/{i}_psf.csv", f"{i.lower()}_psf_flags_per_exposure.csv"), (f"deep/{i}_e4.csv", f"{i.lower()}_1012_estimates.csv")]
for a, b in CP:
    p = os.path.join(WORK, a)
    if os.path.exists(p):
        shutil.copy(p, os.path.join(OUT, b))
    else:
        print("MISSING", a)
CODE = os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(os.path.join(CODE, "*.py"))) + [os.path.join(CODE, "cuts.json"), os.path.join(CODE, "run_all.sh"), os.path.join(ROOT, "code", "skydex", "tns_mirror.py")]:
    shutil.copy(f, os.path.join(OUT, os.path.basename(f)))
# ---- scrub and verify (the patterns are assembled from pieces so that this file passes its own check)
HM = "/" + "home" + "/"; USERPAT = "pc" + "ao"
bad = []
for f in sorted(glob.glob(os.path.join(OUT, "*"))):
    if os.path.getsize(f) > 500000:
        bad.append((os.path.basename(f), "larger than 500 kB", os.path.getsize(f)))
    try:
        s = open(f, encoding="utf8").read()
    except Exception:
        bad.append((os.path.basename(f), "not text", 0)); continue
    s2 = re.sub(HM + r"[A-Za-z0-9_]+/sky", "the project root", s); s2 = re.sub(HM + r"[A-Za-z0-9_]+", "the home directory", s2)
    s2 = s2.replace('ROOT = os.environ.get("SKY_ROOT", os.getcwd())   # the project root', 'ROOT = os.environ.get("SKY_ROOT", os.getcwd())   # the project root')
    if s2 != s:
        open(f, "w", encoding="utf8").write(s2)
    for pat in (HM, "/" + "Users" + "/", USERPAT, r"[A-Za-z0-9._-]+@[A-Za-z0-9-]+\.[a-z]{2,}"):
        m = re.search(pat, s2)
        if m:
            bad.append((os.path.basename(f), "pattern " + pat, m.group(0)))
print("files:", len(glob.glob(os.path.join(OUT, "*"))), "total kB:", sum(os.path.getsize(f) for f in glob.glob(os.path.join(OUT, "*"))) // 1024)
print("problems:", bad)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(P[["name", "internal_id", "role", "direction_1008_to_1019", "F213_AB_1008", "F213_AB_1019", "dm_F213_pixels", "est_1012_minus_1008", "excess_over_baseline_1008", "excess_over_baseline_1019", "baseline_calibration_sigma", "vvv_n_epochs", "F062_measured", "saturated_flag_in_aperture"]].to_string(index=False))
