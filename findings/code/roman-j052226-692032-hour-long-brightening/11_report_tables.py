#!/usr/bin/env python
"""Assemble the final candidate table from the outputs of steps 4, 7, 8, 9 and 10.

Output: work/lmc/results/candidates_final.csv (one row per real-sample survivor of the refined / E /
EnoC11 selections) and a transposed text version candidates_final.txt.
Measured quantities only; nothing here is an interpretation.
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet")
DT_H = 1.9466 / 60


def rd(p, **kw):
    return pd.read_csv(p, **kw) if os.path.exists(p) and os.path.getsize(p) > 2 else pd.DataFrame()


c = rd(os.path.join(RES, "vet_list_cand.csv"))
if not len(c):
    print("no candidates"); sys.exit(0)
c["date_label"] = np.where(c.date == 0, "A", "B")
c["name"] = [f"cand_{d}_d{l}_{int(s)}" for d, l, s in zip(c.det, c.date_label, c.sid)]
v = rd(os.path.join(VET, "vet_summary_cand.csv")); m = rd(os.path.join(RES, "candidate_models.csv"))
col = rd(os.path.join(RES, "cand_colors_summary.csv")); cm = rd(os.path.join(RES, "cand_colors_1006.csv"))
var = rd(os.path.join(RES, "cand_1006_variability.csv")); x = rd(os.path.join(RES, "xmatch_summary.csv"))
rows = []
for _, e in c.iterrows():
    r = dict(name=e["name"], selections=e.selections, det=e.det, date=e.date_label, sid=int(e.sid), ra_deg=round(e.ra, 6), dec_deg=round(e.dec, 6),
             F146_AB=round(e.mag, 3), single_point_sigma_frac=round(e.sigma, 4), trigger_S=round(e.S_pos, 1), dchi2_vs_constant=round(e.dchi2, 1),
             fwhm_h=round(2 * e.hwhm * DT_H, 3), e_fwhm_h=round(2 * e.hwhm * DT_H * e.e_ltE, 3) if np.isfinite(e.e_ltE) else np.nan,
             n_points_in_fwhm=int(e.n_in), n_baseline_before=int(e.n_before), n_baseline_after=int(e.n_after),
             peak_excess_frac=round(e.a * e.sigma, 4), e_peak_excess_frac=round(e.e_a * e.sigma, 4),
             search_fit_u0=round(e.u0, 3), search_fit_e_u0=round(e.e_u0, 2), search_fit_chi2=round(e.chi2, 1), search_fit_ndata=int(e.ndata),
             chi2_in_fwhm_red=round(e.chi2_in_red, 2), baseline_mad_sigma=round(e.mad_out, 2), baseline_step_sigma=round(e.base_step, 2),
             red_noise_factor=round(e.beta_red, 2) if np.isfinite(e.beta_red) else np.nan, residual_trigger_max=round(max(e.S_res_pos, e.S_res_neg), 2),
             asym_res_sigma=round(e.asym_res, 2), dchi2_skew=round(e.dchi2_skew, 1), dchi2_flare_minus_pspl=round(e.dchi2_flare_minus_pspl, 1),
             aperture_ratio=round(e.ap_ratio, 3), aperture_snr=round(e.ap_snr, 1), catalogue_centroid_shift_sigma=f"{e.cdx_sig:+.1f},{e.cdy_sig:+.1f}",
             drift_pix_across_fwhm=round(e.drift_pix, 2))
    mm = m[(m.det == e.det) & (m.date == e.date_label) & (m.sid == e.sid)] if len(m) else m
    if len(mm):
        q = mm.iloc[0]
        r.update(mjd_peak=round(q.mjd_peak, 4), chi2_pointsource_lens=round(q.chi2_pspl_phys, 1), chi2_finite_source_lens=round(q.get("chi2_fs", np.nan), 1),
                 chi2_gaussian=round(q.chi2_gauss, 1), chi2_flare=round(q.chi2_flare, 1), chi2_constant=round(q.chi2_const, 1), n_pts=int(q.n_pts),
                 u0_pointsource_unblended=round(q.u0_phys, 2), tE_pointsource_min=round(q.tE_phys_min, 1), fs_rho=round(q.get("fs_rho", np.nan), 2),
                 fs_u0=round(q.get("fs_u0", np.nan), 2), fs_tE_min=round(q.get("fs_tE_min", np.nan), 1), fs_source_crossing_min=round(q.get("fs_tstar_min", np.nan), 1))
    vv = v[(v.det == e.det) & (v.date == e.date) & (v.sid == e.sid)] if len(v) else v
    if len(vv):
        q = vv.iloc[0]
        for k in ("V1_centroid_ok", "V2_neighbours_ok", "V3_flags_ok", "V4_pixel_ok", "V5_other_date_ok", "V5b_other_date_steady", "V7_shape_ok",
                  "n_neighbours_3as", "nb_max_abs_snr", "dF_cat_nJy", "e_dF_cat", "dF_ap02_nJy", "dF_diff_nJy", "e_dF_diff", "pix_over_cat", "diff_cx", "diff_cy",
                  "diff_peakfrac", "direct_peakfrac", "diff_motion_pix", "diff_motion_null_p95", "diff_motion_percentile", "dq_or_core_in_event",
                  "frac_jump_in", "frac_jump_out", "frac_saturated_in", "frac_donotuse_in", "min_edge_dist_pix", "ref_is_extended", "ref_sharpness",
                  "ref_nn_distance_arcsec", "other_dmag", "other_S_pos", "other_S_neg", "other_binned_rms_percentile", "n_cutout_fail", "phase_n", "phase_amp_min", "phase_amp_max", "phase_chi2"):
            if k in q.index: r[k] = q[k] if not isinstance(q[k], float) else round(q[k], 3)
    cc = col[(col.det == e.det) & (col.date == e.date_label) & (col.sid == e.sid)] if len(col) else col
    if len(cc):
        q = cc.iloc[0]
        for k in q.index:
            if k.endswith("_percentile") or k in ("f062-f146", "f087-f158", "f106-f184", "f146-f213", "n_similar_mag"): r["p1006_" + k] = round(q[k], 3) if pd.notna(q[k]) else np.nan
    c2 = cm[(cm.det == e.det) & (cm.date == e.date_label) & (cm.sid == e.sid)] if len(cm) else cm
    if len(c2):
        r["p1006_ab_mags"] = "; ".join(f"{f.upper()}={mg:.2f}" if pd.notna(mg) else f"{f.upper()}=not detected (0/{int(n)})" for f, mg, n in zip(c2.filt, c2.ab_mag, c2.n_exposures))
    v2 = var[(var.det == e.det) & (var.date == e.date_label) & (var.sid == e.sid)] if len(var) else var
    if len(v2):
        r["p1006_rms_percentiles"] = "; ".join(f"{f.upper()}:{p:.0f}%" for f, p in zip(v2.filt, v2.rms_percentile) if pd.notna(p))
    xx = x[x.name == e["name"]] if len(x) else x
    if len(xx):
        for k in xx.columns:
            if k not in ("name", "ra", "dec"): r["xmatch_" + k] = xx.iloc[0][k]
    rows.append(r)
out = pd.DataFrame(rows); out.to_csv(os.path.join(RES, "candidates_final.csv"), index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 160); pd.set_option("display.max_rows", 500)
txt = out.set_index("name").T.to_string()
open(os.path.join(RES, "candidates_final.txt"), "w").write(txt + "\n"); print(txt)
