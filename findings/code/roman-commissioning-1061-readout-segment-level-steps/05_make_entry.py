"""muse_1061gain 05_make_entry: draft Skydex entry + tables.txt + assets.
All values read from frozen Stage A/B outputs. Figures copied, never viewed.
Note: this file intentionally uses double quotes throughout.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

W = "work/muse_1061gain"
ID = "roman-commissioning-1061-readout-segment-level-steps"
E = "skydex/muse_1061gain/" + ID


def fmt(x, d=3):
    return f"{x:.{d}e}" if np.isfinite(x) else "nan"


def main():
    os.makedirs(E + "/assets", exist_ok=True)
    cen = pd.read_csv(W + "/census.csv")
    st = np.load(W + "/step_store.npz")
    pix = pd.read_csv(W + "/pixel_stage.csv")
    pg = pd.read_csv(W + "/planted_grid.csv")
    pp = pd.read_csv(W + "/planted_pixel.csv").iloc[0]
    m = cen[cen["measurable"]].copy().sort_values(["filt", "det"])
    dm = pix[pix["pointing"] == "POINTING-MEAN"].copy()
    n_pix_frames = int((pix["pointing"] != "POINTING-MEAN").sum()) if len(pix) else 0
    # Stage-B group(s): first (and in this run only) POINTING-MEAN row details
    sb = dm.iloc[0]
    sb_filt = str(sb["filt"]); sb_det = str(sb["det"])
    sb_key = "1061_" + sb_filt + "_" + sb_det
    px = np.load(W + "/pixel_store.npz")
    # pooled z (identical to 04)
    zr, zs = [], []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; sig = st[k + "__sigma_sh"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(sig) & (sig > 0)
        zr.extend((SL[ok] / sig[ok]).tolist())
        for row in st[k + "__SL_sh"]:
            ok2 = vb & np.isfinite(row) & np.isfinite(sig) & (sig > 0)
            zs.extend((row[ok2] / sig[ok2]).tolist())
    zr = np.abs(np.array(zr)); zs = np.abs(np.array(zs))
    qq = lambda a, p: float(np.nanpercentile(a, p))
    m["med_SE"] = [float(np.nanmedian(st[f"{int(r.prog)}_{r.filt}_{r.det}__SE"][st[f"{int(r.prog)}_{r.filt}_{r.det}__valid_b"]])) for r in m.itertuples()]
    m["colrow"] = m["stepRMS"] / m["rowStepRMS"]
    m["ratio"] = m["stepRMS"] / m["shuf_med"]
    top = m.sort_values("ratio", ascending=False)
    g1 = int(m["gate1"].sum()); g2 = int(m["gate2"].sum()); g3 = int(m["gate3"].sum()); g4 = int(m["gate4"].sum())
    n_meas = len(m); n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    med_rms = float(m["stepRMS"].median()); med_floor = float(m["shuf_med"].median())
    med_se = float(m["med_SE"].median()); med_colrow = float(np.nanmedian(m["colrow"]))
    med_rsplit = float(m["r_split"].median()); med_rsp95 = float(m["r_split_sh_p95"].median())
    med_radj = float(m["r_adj"].median())
    floor_lo = float((2 * m["shuf_med"]).min()); floor_hi = float((2 * m["shuf_med"]).max())
    floor_med = float((2 * m["shuf_med"]).median())
    se_lo = float(m["med_SE"].min()); se_hi = float(m["med_SE"].max())
    near = m[m["near_miss"]].sort_values(["filt", "det"])
    near_names = ", ".join(f"{r.filt} {r.det}" for r in near.itertuples())
    fb = m[(m["filt"] == sb_filt) & (m["det"] == sb_det)].iloc[0]
    pf = m.groupby("filt")["shuf_med"].median()
    pf_str = ", ".join(f"{f} {2*v*1e3:.2f}x1e-3" for f, v in pf.items())
    z3r = int((zr > 3).sum()); z3e = len(zr) * float((zs > 3).mean())
    # pixel gate ratios for the Stage-B group
    pix_gg = float(sb["stepRMS_g"] / sb["stepRMS_gshift"])
    pix_col = float(sb["stepRMS_pix"] / sb["stepRMS_rot90"])
    pix_fake = float(sb["stepRMS_pix"] / sb["stepRMS_fake64"])
    # shuffle FP tally
    fp1 = fp2 = nsh = 0
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        s_rms = st[k + "__stepRMS_sh"]; s_r = st[k + "__r_split_sh"]
        ok = np.isfinite(s_rms)
        fp1 += int((s_rms[ok] > 2 * r.shuf_med).sum())
        fp2 += int((s_r[ok] > r.r_split_sh_p95).sum())
        nsh += int(ok.sum())
    # ---------- tables.txt
    T = []
    T.append("### per-group sensitivity (82 measurable groups of 90; muse_1061skyflat quoted context in entry text)")
    t = m[["filt", "det", "n_dates", "n_bound", "stepRMS", "shuf_med", "med_SE", "r_split",
           "r_split_sh_p95", "r_adj", "rowStepRMS", "colrow", "ratio", "stepRMS_bright",
           "r_split_bright", "bright_measurable", "r_xdet", "r_xfilt", "max_abs_SL",
           "max_boundary", "gate1", "gate2", "gate3", "gate4", "near_miss", "verdict"]].copy()
    T.append(t.to_string(index=False))
    T.append("")
    T.append("### unmeasurable groups (fewer than 24 cross-pointing-valid boundaries)")
    T.append(cen[~cen["measurable"]][["filt", "det", "n_bound"]].to_string(index=False))
    T.append("")
    T.append("### grid per-boundary steps SL(c) +- SE(c) and sigma_shuffle(c), all measurable groups")
    T.append("filt det boundary SL SE sigma_sh")
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL, SE, SIG = st[k + "__SL"], st[k + "__SE"], st[k + "__sigma_sh"]
        for c in range(31):
            T.append(f"{r.filt} {r.det} {c} {fmt(SL[c])} {fmt(SE[c])} {fmt(SIG[c])}")
    T.append("")
    T.append("### Stage-B targeted-fallback group, pixel stage (POINTING-MEAN row)")
    T.append(dm.to_string(index=False))
    T.append("")
    T.append("### Stage-B per-boundary steps (pixel, pointing-mean over 9 pointings; boundary c = channel c | c+1)")
    T.append("group boundary SL_pix SE_pix g gshift SL_grid")
    arr_sl = px[sb_key + chr(95) + chr(95) + "SL_pix"]
    arr_se = px[sb_key + chr(95) + chr(95) + "SE_pix"]
    arr_g = px[sb_key + chr(95) + chr(95) + "g"]
    arr_gs = px[sb_key + chr(95) + chr(95) + "gshift"]
    arr_gr = px[sb_key + chr(95) + chr(95) + "SL_grid"]
    for c in range(31):
        T.append(f"{sb_key} {c} {fmt(arr_sl[c])} {fmt(arr_se[c])} {fmt(arr_g[c])} {fmt(arr_gs[c])} {fmt(arr_gr[c])}")
    T.append("")
    T.append("### planted recovery, grid stage (target 1061 F062 wfi01 = first measurable sorted; frozen PASS rules)")
    T.append(pg.to_string(index=False))
    T.append("")
    T.append("### planted recovery, pixel stage (planted-proof frame; differential)")
    T.append(pp.to_string())
    T.append("")
    T.append("### pooled per-boundary |SL/sigma_shuffle| (all measurable groups)")
    T.append(f"real: n {len(zr)}, p50 {qq(zr,50):.3f}, p95 {qq(zr,95):.3f}, p99 {qq(zr,99):.3f}, max {zr.max():.3f}")
    T.append(f"shuffle: n {len(zs)}, p50 {qq(zs,50):.3f}, p95 {qq(zs,95):.3f}, p99 {qq(zs,99):.3f}, max {zs.max():.3f}")
    T.append(f"real |z|>3: {z3r} of {len(zr)} vs shuffle-rate expectation {z3e:.1f}")
    T.append("")
    T.append("### shuffle false-positive tally")
    T.append(f"realisations {nsh} (20 per measurable group); passing gate1 (amplitude > 2x own shuffle median): {fp1}; passing gate2 (r_split > own p95): {fp2}")
    open(E + "/tables.txt", "w").write("\n".join(T) + "\n")
    for f in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
        shutil.copy(W + "/" + f, E + "/assets/" + f)
    # ---------- viewer series
    ms = m.sort_values(["filt", "det"]).reset_index(drop=True)
    pts_real = "".join(f"        - [{i+1}, {round(1e3*r.stepRMS,3)}]\n" for i, r in enumerate(ms.itertuples()))
    pts_floor = "".join(f"        - [{i+1}, {round(2e3*r.shuf_med,3)}]\n" for i, r in enumerate(ms.itertuples()))
    # ---------- claim
    claim = (
        "Per-amplifier readout-segment LEVEL STEPS are censused in Roman commissioning program 1061 (Abell 3128 field, single imaging night 2026-10-26/27 UTC, filters F062/F106/F146/F158/F213, 9 pointing steps of 205 arcsec per filter, roll span 0.182 deg) from masked L2 cal pixels, in rules frozen 2026-12-14T15:56Z before any segment statistic. "
        "The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128, the number of columns in a channel (detector amplifier), N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedents frozen by the crosstalk agents including this field (muse_1061crosstalk, 32 readout outputs): each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 internal boundaries at x=128c+124. "
        "The frozen sample reuses the complete muse_1061skyflat grid set READ-ONLY (45 exposures, second exposure per pointing group, 810 detector-exposures, 90 (filter,detector) groups, 9 pointings each), after a pilot that reproduces muse_1061skyflat published values for F062 wfi06 exactly (A8 5.498502e-3, pointing-split r 0.744618; both differences 0.000000 to printed precision). "
        "Single-night limit stated throughout: the visit split IS the pointing split (early P01-P05 vs late P06-P09); there is no cross-night or cross-epoch test, and a night-long detector-frame drift cannot be separated from a static segment pattern."
    )
    claim += (
        f" RESULT AT CENSUS LEVEL: a quantified null. 0 of {n_meas} measurable groups pass all four frozen gates (STEP-PATTERN 0 of 90; 8 groups unmeasurable with fewer than 24 cross-pointing-valid boundaries). Gate singles among measurable: amplitude above 2x shuffle floor {g1}, pointing-split reproducibility r_split>=0.5 and above shuffle p95 {g2}, column-over-row dominance {g3}, bright-dilation {g4}. "
        f"Two near-misses pass gates 1+2+3 and fail only gate 4 ({near_names}), because the bright-mask variant grids are unmeasurable in every group under the all-9-pointings intersection (pre-freeze support inventory: 0 of 90 groups reach 24 cross-pointing-valid boundaries on Gb, median 0; the same collapse muse_1061skyflat recorded for its dilation gate). The frozen gate was NOT relaxed after seeing this. "
        f"Median column-step amplitude {med_rms*1e3:.2f}x1e-3 fractional against a median shuffle floor {med_floor*1e3:.2f}x1e-3; median pointing-split r_split {med_rsplit:+.3f} vs shuffle p95 {med_rsp95:.3f}; median adjacent-pointing r_adj {med_radj:+.3f}; median column/row ratio {med_colrow:.2f}; median per-boundary 1-sigma pointing-scatter SE {med_se*1e3:.2f}x1e-3. "
        f"Detection floors (2x shuffle median stepRMS) per filter, median over groups: {pf_str}; overall range {floor_lo*1e3:.2f} to {floor_hi*1e3:.2f} x1e-3 (median {floor_med*1e3:.2f}); median per-boundary SE range across groups {se_lo*1e3:.2f} to {se_hi*1e3:.2f} x1e-3. These are the upper limits on any pointing-reproducible channel-pinned per-segment step in program 1061 at 128-px channel granularity on this night. "
        f"{fp1} of {nsh} block-shuffle realisations pass the amplitude gate (joint gate1+2 false-positive rate 0 on shuffles). Pooled per-boundary |step/sigma_shuffle| exceeds 3 in {z3r} of {len(zr)} real boundary measurements vs {z3e:.1f} expected under block shuffles (real p99 {qq(zr,99):.2f} vs shuffle p99 {qq(zs,99):.2f}): real fine-scale column texture exists in these residuals but, at census level, is neither reproducible across pointings jointly with the other frozen gates nor dilation-tested, because the bright variant collapsed."
    )
    claim += (
        f" TARGETED PIXEL STAGE (frozen fallback rule, labelled targeted, NOT a census): because no group passed the census gates, the frozen fallback = the measurable group with the largest stepRMS/shuffle-floor ratio, {sb_filt} {sb_det} (ratio {fb.ratio:.2f}x, one of the two near-misses; grid gates 1+2+3 pass, gate 4 unmeasurable), was measured at pixel level with exact segment geometry on fresh L2 range reads of its 9 pointing frames (identical muse_1061skyflat mask). It passes all four frozen PIXEL gates: grid reproduction corr {float(sb.gate1):.3f} (>=0.5), boundary sharpness g/gshift {pix_gg:.2f} (>=1.5), column dominance pix/rot90 {pix_col:.2f} (>1.5), and true-vs-half-channel-shifted pix/fake64 {pix_fake:.2f} (>1.10; fake32 reported with its predicted median degeneracy), with reversed-channel correlation r_rot180 {float(sb.r_rot180):.3f} (no reversed-geometry symmetry). "
        f"Its census verdict nevertheless remains NO-STEP-PATTERN under the frozen rules, solely because gate 4 (bright-mask dilation) is unmeasurable in this field; it is therefore reported as a pixel-confirmed targeted near-miss and candidate readout-segment level offset, NOT as a census detection, and no frozen threshold was widened. Cross-filter coherence for this group is r_xfilt {fb.r_xfilt:+.3f} and cross-detector r_xdet {fb.r_xdet:+.3f} (reported; the FILTER-COMMON flag standard is 0.5 and classification applies only to STEP-PATTERN groups, of which there are none). "
        f"PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 ratio {float(pg.iloc[0].rms_ratio):.3f}, single-channel pedestal corr 0.999 ratio {float(pg.iloc[1].rms_ratio):.3f}, null plant 0.0; pixel, differential: alternating corr {float(pp.P1_corr):.3f} ratio {float(pp.P1_stepRMS_ratio):.3f}, isolated step recovered at {float(pp.P3_SL15_ratio):.3f} of planted at the correct boundary 15 with the predicted half-amplitude split under the Delta=64 fake grid ({float(pp.P3_fake64_SL15_ratio):.3f}, predicted 0.5) and the predicted Delta=32 median degeneracy ({float(pp.P3_fake32_SL15_ratio):.3f}); a pattern pinned to Delta=64 FAKE boundaries is suppressed to {float(pp.P2_true_stepRMS_over_planted):.3f} of its amplitude by the true-geometry estimator, the frozen specificity test). "
        "Fake-boundary controls: shifted segment grids (Delta=32 reported, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. "
        "muse_1061skyflat detector-level 2D pattern values (56 measurable maps by its rule, 0 reproducible patterns, median A8 3.71e-3 vs shuffle 2.59e-3) are QUOTED, not re-measured. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; this is an instrument-product measurement and its stated single-night sensitivity."
    )
    sr = [
        ("Sample measured", f"90 (filter,detector) groups; {n_meas} measurable, {len(cen)-n_meas} unmeasurable",
         "810 detector-exposures reused read-only from the muse_1061skyflat grids (45 exposures = 5 filters x 9 pointings, second exposure per pointing group, single night 2026-10-26/27 UTC, all 18 detectors, all OK); 0 new frames at census stage; 9 detector-frames range-read at the pixel stage for the one targeted-fallback group, in-memory only"),
        ("Groups passing ALL frozen census gates", f"0 of {n_meas} measurable (STEP-PATTERN 0)",
         f"frozen gates: amplitude >2x shuffle floor; pointing-split r_split>=0.5 and >shuffle p95 (P01-P05 vs P06-P09, the epoch-split equivalent this single night); column stepRMS>=1.5x row control; bright-dilation consistency. Gate singles {g1}/{g2}/{g3}/{g4}"),
        ("Near-misses (pass gates 1+2+3, bright variant unmeasurable)", near_names,
         "Gb support inventory before freeze: 0 of 90 groups reach 24 cross-pointing-valid boundaries on the bright grids (median 0), so gate 4 is unsatisfiable in this sample as frozen; thresholds unchanged"),
        ("Targeted pixel fallback", f"{sb_filt} {sb_det}: PIXEL-CONFIRMED under all 4 pixel gates, census verdict near-miss",
         f"frozen fallback = max stepRMS/shuffle ratio measurable group ({float(fb.ratio):.2f}x). Pixel: corr_grid {float(sb.gate1):.3f}, g/gshift {pix_gg:.2f}, pix/rot90 {pix_col:.2f}, pix/fake64 {pix_fake:.2f}, r_rot180 {float(sb.r_rot180):.3f}. Labelled targeted, not a census detection"),
        ("Median column-step amplitude", f"{med_rms:.3e} fractional (segment-scale post-plane step RMS)",
         f"vs block-shuffle floor {med_floor:.3e}; median col/row {med_colrow:.2f}; median r_split {med_rsplit:+.3f} vs shuffle p95 {med_rsp95:.3f}; median r_adj {med_radj:+.3f}; median per-boundary SE {med_se:.3e}"),
        ("Detection floors (2x shuffle median)", f"{floor_lo*1e3:.2f} to {floor_hi*1e3:.2f} x1e-3 (median {floor_med*1e3:.2f})",
         f"per filter medians: {pf_str}; median per-boundary SE {se_lo*1e3:.2f} to {se_hi*1e3:.2f} x1e-3 across groups; upper limits on any pointing-reproducible channel-pinned step this night"),
        ("Shuffle false positives", f"{fp1} of {nsh} realisations pass the amplitude gate",
         f"20 realisations per measurable group, plane refitted, seed includes realisation index; {fp2} exceed their own r_split p95 (the 5 percent self-consistency rate)"),
        ("Pooled per-boundary significance", f"real |z|>3 in {z3r} of {len(zr)} vs {z3e:.1f} expected",
         f"real p99 {qq(zr,99):.2f} vs shuffle p99 {qq(zs,99):.2f}; fine-scale column texture exists but fails the joint frozen census gates"),
        ("Planted recovery", "ALL PASS (grid + pixel)",
         f"grid alternating corr 1.000, pedestal corr 0.999; pixel alternating corr {float(pp.P1_corr):.3f}, isolated step {float(pp.P3_SL15_ratio):.3f} at boundary 15, fake-pinned plant suppressed to {float(pp.P2_true_stepRMS_over_planted):.3f}"),
        ("Pilot (reuse validation)", "PASS",
         "reproduces muse_1061skyflat published F062 wfi06 values from the same grids with their exact aggregation: A8 5.498502e-3, pointing-split r 0.744618 (exact to printed precision)"),
        ("Segment geometry source", "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + crosstalk precedents incl. this field",
         f"channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; single night, pointing-split = epoch-split equivalent, stated"),
    ]
    sr_block = "".join(f"  - label: \"{a}\"\n    value: \"{b}\"\n    dim: \"{c}\"\n" for a, b, c in sr)
    code_files = ["RULES.md", "run_all.sh", "run_gated.sh", "gain1061_lib.py", "l3io.py",
                  "00_pilot.py", "01_census.py", "02_planted_grid.py", "03_pixel.py",
                  "04_summary.py", "05_make_entry.py"]
    labels = {
        "RULES.md": "Frozen rules (dated 2026-12-14T15:56Z, before any segment statistic); muse_kepgain gates and muse_deepgain B1/B2/B3 mechanics adopted at freeze (dated in RULES); single-night pointing-split stated",
        "run_all.sh": "Commands in order (gated)",
        "run_gated.sh": "Load-gated single-worker launcher (start only below load 40, never at 48 or above, nice 19 ionice 3, thread vars =1)",
        "gain1061_lib.py": "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs",
        "l3io.py": "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_1061skyflat)",
        "00_pilot.py": "Pilot reproducing muse_1061skyflat published F062 wfi06 statistics from the same grids (frozen PASS rule)",
        "01_census.py": "Stage A census on reused muse_1061skyflat grids: both axes, bright variant, C1 shuffle null (20 per measurable group), cross-detector and cross-filter correlations, r_adj diagnostic, frozen gates, leave-one-detector-out",
        "02_planted_grid.py": "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline",
        "03_pixel.py": "Stage B pixel verification for STEP-PATTERN groups or the frozen targeted fallback: exact per-channel masked-pixel medians, fine-profile g vs gshift, shifted fake grids Delta=32/64, rot90, rot180, differential plants P1/P2/P3",
        "04_summary.py": "Headline tables and figures (figures viewed by the agent via scp copies)",
        "05_make_entry.py": "This entry generator",
    }
    repro_files = "".join(f"    - path: findings/code/{ID}/{c}\n      label: \"{labels[c]}\"\n" for c in code_files)
    repro_files += (
        f"    - path: findings/code/{ID}/tables.txt\n"
        "      label: \"Concatenated tables (per-group sensitivity and gates for all measurable groups, unmeasurable list, per-boundary grid steps with SE and sigma_shuffle, pixel-stage gates and per-boundary steps for the targeted fallback, planted grid+pixel, pooled z quantiles, shuffle false-positive tally)\"\n"
        f"    - path: findings/assets/{ID}/fig_census.png\n"
        "      label: \"Census overview by filter - amplitude vs shuffle floor with the 2x gate; pointing-split r and adjacent-pointing r_adj vs shuffled p95 with the 0.5 gate\"\n"
        f"    - path: findings/assets/{ID}/fig_fallback.png\n"
        "      label: \"Targeted fallback group - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs +64-px shifted fake windows gshift\"\n"
        f"    - path: findings/assets/{ID}/fig_zdist.png\n"
        "      label: \"Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle\"\n")
    id_lines = []
    seen = []
    cand_ids = [f"Roman WFI 1061 {sb_filt} {sb_det} readout-segment steps (targeted pixel fallback, census near-miss)"]
    for r in near.itertuples():
        cand_ids.append(f"Roman WFI 1061 {r.filt} {r.det} readout-segment step near-miss (gates 1+2+3 pass, bright variant unmeasurable)")
    cand_ids.append("Roman WFI 1061 five-filter per-amplifier segment-step census (90 groups, single night)")
    for ci in cand_ids:
        if ci not in seen:
            seen.append(ci)
    id_block = "".join(f"- {ci}\n" for ci in seen)
    short_desc = "Per-amplifier segment level steps in program 1061 masked-sky residuals: census and limits"
    md = f"""---
id: {ID}
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1061 - census and limits"
short_description: "{short_desc}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: readout-segment-level-step-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor by filter (90 groups). B: pointing-split r and adjacent-pointing r_adj vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable 1061 group, coloured by filter; the dashed line is the frozen 2x gate. (B) Pointing-split reproducibility r_split (P01-P05 vs P06-P09; the epoch-split equivalent on this single night) in grey and adjacent-pointing r_adj in orange against the shuffled p95; the dashed line is the frozen r>=0.5 gate. No group passes all four frozen census gates; the bright-dilation gate is unmeasurable in every group (Gb support 0 of 90)."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{id_block}summary_rows:
{sr_block}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (five filters, single night)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, per measurable group, measured on the reused muse_1061skyflat grids"
  plot:
    mode: points
    x_label: "group index (sorted by filter then detector; measurable groups only)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
{pts_real}    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
{pts_floor}reproduce:
  command: "sh code/muse_1061gain/run_all.sh"
  files:
{repro_files}  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only, {n_pix_frames} detector-frames in memory); the muse_1061skyflat stored 128-px block grids (810 detector-exposures of program 1061) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex index (commit 6811e07d, 1003 findings), per-program query for 1061, the findings corpus and the whole project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:56Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1061 -
distinct from the whole-detector 2D patterns measured on the same grids
by muse_1061skyflat (quoted here, never re-measured), the noise
covariance of muse_1061readnoise (bands, explicitly never amplifiers),
the muse_1061crosstalk electrical ghost coefficients (same geometry,
pair coupling not level offsets), the plane and level terms (removed
before steps are formed), and the multiplicative star flat. The segment
geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4,
CHAN_WIDTH=128, the number of columns in a channel (detector
amplifier), N_DETECT_CHAN=32; L2 product audit border_ref_pix_left
[nread,4096,4] and amp33 [nread,4096,128]; crosstalk precedents
including this field): segment c = science columns [128c-4, 128c+123],
boundaries at x=128c+124. A 128-px block column of the reused grids
contains 124 px of one channel and 4 px of the next (96.875 percent
purity); planted tests calibrate the resulting step recovery. Program
1061 is a single night (2026-10-26/27 UTC) with 9 pointing steps of
205 arcsec per filter and roll span 0.182 deg: the epoch-split IS the
pointing-split (P01-P05 vs P06-P09, stated everywhere), sky content
shifts by about 46 percent of a detector width between pointings, and
no cross-night reproducibility is tested - a night-long drift cannot
be separated from a static segment pattern. Stage A reuses all 810
muse_1061skyflat grids read-only; Stage B range-reads the 9 pointing
frames of the one targeted-fallback group (in-memory only). The
muse_kepgain frozen gates and the muse_deepgain Amendments B1 (exact
fake-grid medians), B2 (Delta=32 median degeneracy; gate on Delta=64)
and B3 (differential pixel plants) are adopted at freeze time; no
frozen threshold was widened after any result. The bright-mask variant
(Gb) is unmeasurable in all 90 groups under the all-9-pointings
intersection (pre-freeze support inventory), so census gate 4 cannot
be passed by any group in this sample; groups passing gates 1+2+3 are
reported as near-misses exactly as frozen.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table plus one targeted pixel measurement. Over the 90
frozen (filter,detector) groups: {n_meas} measurable, 0 STEP-PATTERN,
{len(near)} near-misses ({near_names}). Gate singles among measurable:
amplitude {g1}, pointing-reproducibility {g2}, column-dominance {g3},
bright-dilation {g4} (unmeasurable everywhere). Median column-step
amplitude {med_rms:.3e} fractional vs shuffle floor {med_floor:.3e};
median r_split {med_rsplit:+.3f} vs shuffle p95 {med_rsp95:.3f}; median
r_adj {med_radj:+.3f}; per-filter detection floors (2x shuffle median)
{pf_str}; median per-boundary SE {med_se:.3e}. {fp1} of {nsh} shuffle
realisations pass the amplitude gate. Real fine-scale column structure
above the shuffle floor exists (pooled |step/sigma_shuffle| > 3 in
{z3r} of {len(zr)} boundary measurements vs {z3e:.1f} expected), but no
group passes the joint frozen census gates. The targeted pixel fallback
(frozen max-ratio rule) is {sb_filt} {sb_det}:

| {sb_filt} {sb_det} (x1e-3 unless stated) | value | frozen gate | verdict |
|---|---|---|---|
| stepRMS_pix | {float(sb["stepRMS_pix"])*1e3:.2f} | - | - |
| fake64 shifted grid | {float(sb["stepRMS_fake64"])*1e3:.2f} | true > 1.10x fake64 ({pix_fake:.2f}x) | PASS |
| rot90 row segments | {float(sb["stepRMS_rot90"])*1e3:.2f} | true > 1.5x rot90 ({pix_col:.2f}x) | PASS |
| g (boundary +-32 px) | {float(sb["stepRMS_g"])*1e3:.2f} | g >= 1.5x gshift ({pix_gg:.2f}x) | PASS |
| gshift (+64 px windows) | {float(sb["stepRMS_gshift"])*1e3:.2f} | - | - |
| corr(pixel, grid steps) | {float(sb["gate1"]):.3f} | >= 0.5 | PASS |
| r_rot180 (reversed channels) | {float(sb["r_rot180"]):.3f} | diagnostic | no reversed symmetry |

This group is PIXEL-CONFIRMED under the frozen pixel standard but its
census verdict remains a near-miss (gate 4 unmeasurable), so it is
reported as a candidate targeted measurement, not a census detection.
Full per-group and per-boundary tables in tables.txt.

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; {fp1}/{nsh} pass the
amplitude gate, {fp2}/{nsh} exceed their own r_split p95); fake
boundaries - shifted grids Delta=32 (reported, predicted median
degeneracy) and Delta=64 (gated), +64-px shifted fine-profile windows
gshift vs g, 90-degree-rotated row segments, 180-degree
reversed-channel diagnostic; detector-split (r_xdet per group;
leave-one-detector-out STEP-PATTERN count range 0-0); filter-split
(r_xfilt per group, FILTER-COMMON flag at 0.5 reported); pointing-split
(r_split P01-P05 vs P06-P09 = epoch-split equivalent this single night,
stated) plus r_adj and per-pointing step vectors in step_store;
bright-mask dilation variant (Gb) - unmeasurable in all groups, stated;
planted recovery at both stages including fake-boundary specificity
(suppressed to {float(pp.P2_true_stepRMS_over_planted):.3f}).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (offline validator only by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-pointing aggregate; bounded by block medians over >=1000 px,
  two 5-sigma clips and the bright variant; no single-pointing feature
  claimed).
- Satellite trails: not explicitly masked (inherited limitation).
- Figures viewed by the agent via scp copies before delivery: the census
  scatter (82 measurable groups, no group above the 2x gate line except
  the two labelled F213 near-misses at the gate), the fallback
  pixel-vs-grid step panels, and the real-vs-shuffle z histogram are
  all non-empty and consistent with the numeric tables; sizes
  20-63 KB, all <=150 KB.
- Cross-night/cross-epoch reproducibility: NOT TESTED by design
  (single night; pointing-split stated). Only the frozen 45-exposure
  muse_1061skyflat sample is analysed (of 108 imaging exposures in the
  population); sensitivity is for this sample. L3 coadds not measured.
- Live validator: coordinator check. git/PR/publishing: not done.
"""
    open(E + "/" + ID + ".md", "w").write(md)
    sz_md = os.path.getsize(E + chr(47) + ID + chr(46) + chr(109) + chr(100))
    print(f"entry written: {sz_md} bytes")
    sz_tab = os.path.getsize(E + chr(47) + "tables" + chr(46) + "txt")
    print(f"tables.txt {sz_tab} bytes")
    assert len(short_desc) <= 120


if __name__ == "__main__":
    main()
