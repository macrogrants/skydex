#!/usr/bin/env python3
"""Build catalog.csv and summary.json for the 12 candidates from inputs/ (detections.csv, pipeline_flags.csv) and the
cross-check tables (crosschecks_known.csv from known_object_check.py, skydex_crossmatch.csv from skydex_crossmatch.py).
Every number quoted in the Skydex entry comes from catalog.csv or summary.json.
usage: python3 build_catalog.py
"""
import os, json, math, datetime, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(HERE, "inputs")
det = pd.read_csv(f"{IN}/detections.csv"); fl = pd.read_csv(f"{IN}/pipeline_flags.csv").set_index("obj_id")
ck = pd.read_csv(f"{HERE}/crosschecks_known.csv").set_index("obj_id"); sx = pd.read_csv(f"{HERE}/skydex_crossmatch.csv").set_index("obj_id")
def utc(m): return (datetime.datetime(1858, 11, 17)+datetime.timedelta(days=float(m))).strftime("%Y-%m-%d %H:%M:%S")
rows = []
for oid, g in det.groupby("obj_id"):
    g = g.sort_values("mjd_utc"); f = fl.loc[oid]; t = g.mjd_utc.values; tref = float(f.mjd_utc_ref)
    cd = math.cos(math.radians(g.dec_deg.mean())); r0, d0 = g.ra_deg.mean(), g.dec_deg.mean()
    x = (g.ra_deg.values-r0)*cd*3600; y = (g.dec_deg.values-d0)*3600; h = (t-tref)*24
    deg = int(f.fit_deg); px = np.polyfit(h, x, deg); py = np.polyfit(h, y, deg)
    ra_ref = r0+np.polyval(px, 0)/3600/cd; de_ref = d0+np.polyval(py, 0)/3600
    vx, vy = np.polyval(np.polyder(px), 0), np.polyval(np.polyder(py), 0)
    rms = float(np.sqrt(np.mean((np.polyval(px, h)-x)**2+(np.polyval(py, h)-y)**2)))
    # linear fit (mean rate over the whole arc) for comparison
    lx = np.polyfit(h, x, 1); ly = np.polyfit(h, y, 1)
    nF = g["filter"].value_counts().to_dict()
    pa = math.degrees(math.atan2(vx, vy)) % 360
    k = g.kron_ab.values
    rows.append(dict(
        obj_id=oid, detector=g.detector.iloc[0], n_det=len(g), n_F146=nF.get("F146", 0), n_F106=nF.get("F106", 0), n_F158=nF.get("F158", 0), n_filters=len(nF),
        utc_first=utc(t.min()), utc_last=utc(t.max()), arc_h=round((t.max()-t.min())*24, 2), mjd_ref_utc=round(tref, 6),
        ra_ref_deg=round(ra_ref, 6), dec_ref_deg=round(de_ref, 6),
        rate_ra_cosdec_arcsec_h=round(vx, 2), rate_dec_arcsec_h=round(vy, 2), speed_arcsec_per_h=round(math.hypot(vx, vy), 2), pa_deg=round(pa, 1),
        mean_rate_linear_arcsec_h=round(math.hypot(lx[0], ly[0]), 2), fit_degree=deg, fit_rms_arcsec=round(rms, 3),
        kron_ab_median=round(float(np.median(k)), 2), kron_ab_min=round(float(k.min()), 2), kron_ab_max=round(float(k.max()), 2),
        pipeline_check_speed_arcsec_h=round(float(f.speed_ashr), 2), pipeline_check_ra_diff_arcsec=round(abs(ra_ref-f.ra_ref)*cd*3600, 3),
        pix_snr_stack_in_arc=round(f.pix_snr_stack_in_arc, 1), pix_snr_independent_epochs=round(f.pix_snr_independent_epochs, 1), n_independent_epochs=int(f.n_independent_epochs),
        pix_snr_half1=round(f.snr_half1, 1), pix_snr_half2=round(f.snr_half2, 1),
        pix_snr_F146=f.snr_F146, pix_snr_F106=f.snr_F106, pix_snr_F158=f.snr_F158,
        diffap_ab_F146=f.mag_F146, diffap_ab_F106=f.mag_F106, diffap_ab_F158=f.mag_F158,
        chip_null_threshold_ndet=int(f.chip_thr), streak_ratio=f.streak_ratio, near_diagonal_pa=bool(f["diag"]), min_edge_distance_px=round(f.edge_min_px, 1),
        static_template_snr_max=round(f.static_snr_max, 1), jump_flag_fraction=round(f.jump_frac, 2),
        orbit_lab_eye_vet=f.orbit_lab_eye_vet, r_au_16=round(f.r_16, 2), r_au_50=round(f.r_50, 2), r_au_84=round(f.r_84, 2), p_mba=round(f.P_mba, 2), p_inner=round(f.P_inner, 2), class_est=f.class_est,
        sbident_nearest=ck.loc[oid, "sbident_nearest"], sbident_nearest_sep_arcsec=ck.loc[oid, "sbident_nearest_sep_arcsec"], sbident_nearest_dRate=ck.loc[oid, "sbident_nearest_dRate_arcsec_h"],
        known_object_match=("none" if (ck.loc[oid, "sbident_match"] == "none" and ck.loc[oid, "horizons3sig_match"] == "none" and ck.loc[oid, "skybot_match"] == "none" and ck.loc[oid, "mpchecker_match"] == "none") else "CHECK"),
        skydex_closest=f"{sx.loc[oid, 'closest_skydex_entry']}/{sx.loc[oid, 'closest_skydex_track']}", skydex_closest_sep_arcsec=sx.loc[oid, "median_sep_arcsec"], skydex_closest_dRate=sx.loc[oid, "rate_diff_arcsec_h"], skydex_same_object=sx.loc[oid, "same_object"]))
C = pd.DataFrame(rows)
# ---- checklist flags (rules fixed before the table was read; each is a documented weakness, none is a veto) ----
def flags(r):
    out = []
    if r.n_det <= r.chip_null_threshold_ndet: out.append("n_det at the chip's null-run threshold")
    if r.pix_snr_independent_epochs < 10: out.append("independent-epoch S/N < 10")
    if r.min_edge_distance_px < 10: out.append("track within 10 px of a detector edge")
    if r.near_diagonal_pa: out.append("PA near the detector diagonal (streak direction)")
    if r.n_filters == 1: out.append("one filter only")
    if r.streak_ratio > 1.4: out.append("streak ratio > 1.4")
    if r.orbit_lab_eye_vet in ("not_seen", "marginal"): out.append("eye vet '" + r.orbit_lab_eye_vet + "' (pixel test later passed)")
    if min(r.pix_snr_half1, r.pix_snr_half2) < 10: out.append("a split half S/N < 10")
    return out
C["flags"] = [" | ".join(flags(r)) for r in C.itertuples()]; C["n_flags"] = [len(flags(r)) for r in C.itertuples()]
C["tier"] = np.where(C.n_flags <= 2, "A", np.where(C.n_flags <= 4, "B", "C"))
C = C.sort_values("obj_id").reset_index(drop=True)
C.to_csv(f"{HERE}/catalog.csv", index=False)
S = dict(n_objects=len(C), n_detections=int(C.n_det.sum()), n_det_range=[int(C.n_det.min()), int(C.n_det.max())], arc_h_range=[float(C.arc_h.min()), float(C.arc_h.max())],
         speed_range=[float(C.speed_arcsec_per_h.min()), float(C.speed_arcsec_per_h.max())], kron_ab_median_range=[float(C.kron_ab_median.min()), float(C.kron_ab_median.max())],
         tiers=C.tier.value_counts().to_dict(), n_single_filter=int((C.n_filters == 1).sum()), known_object_matches=int((C.known_object_match != "none").sum()),
         skydex_same_object=int((C.skydex_same_object == "yes").sum()), max_pipeline_check_ra_diff_arcsec=float(C.pipeline_check_ra_diff_arcsec.max()),
         max_pipeline_check_speed_diff=float((C.speed_arcsec_per_h-C.pipeline_check_speed_arcsec_h).abs().max()), fit_rms_arcsec_range=[float(C.fit_rms_arcsec.min()), float(C.fit_rms_arcsec.max())],
         pix_snr_independent_range=[float(C.pix_snr_independent_epochs.min()), float(C.pix_snr_independent_epochs.max())])
json.dump(S, open(f"{HERE}/summary.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140)
print(C[["obj_id", "detector", "n_det", "n_filters", "arc_h", "speed_arcsec_per_h", "pa_deg", "kron_ab_median", "fit_rms_arcsec", "pix_snr_independent_epochs", "min_edge_distance_px", "n_flags", "tier", "known_object_match", "skydex_same_object", "pipeline_check_ra_diff_arcsec"]].to_string())
print(C[["obj_id", "flags"]].to_string()); print(json.dumps(S, indent=1))
