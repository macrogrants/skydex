"""muse_1007gain 05_make_entry: draft Skydex entry + tables.txt + assets.
All values are read from the frozen Stage A/B outputs; nothing is hardcoded
except the frozen muse_1007skyflat quoted values and the entry text
structure. Figures are copied after generation; the agent views them via
transferred copies before finishing (viewing only, no Mac compute).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

W = "work/muse_1007gain"
E = "skydex/muse_1007gain/roman-commissioning-1007-amplifier-segment-level-steps"
ID = "roman-commissioning-1007-amplifier-segment-level-steps"
# muse_1007skyflat published near-pass values (maps_summary.csv), QUOTED:
KS_F062W01_A8 = 14.75914905256524    # x1e-3
KS_F062W01_RSPLIT = 0.6593581961380994


def fmt(x, d=3):
    return f"{x:.{d}e}" if np.isfinite(x) else "nan"


def grp(r):
    return f"{r.filt} {r.det}"


def main():
    os.makedirs(f"{E}/assets", exist_ok=True)
    cen = pd.read_csv(f"{W}/census.csv")
    st = np.load(f"{W}/step_store.npz")
    px = np.load(f"{W}/pixel_store.npz")
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    pg = pd.read_csv(f"{W}/planted_grid.csv")
    pp = pd.read_csv(f"{W}/planted_pixel.csv").iloc[0]
    m = cen[cen["measurable"]].copy().sort_values(["filt", "det"])
    dm = pix[pix["unit"] == "POINTING-MEAN"].set_index(["prog", "filt", "det"])

    zr, zs = [], []
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL = st[k + "__SL"]; sig = st[k + "__sigma_sh"]; vb = st[k + "__valid_b"]
        ok = vb & np.isfinite(SL) & np.isfinite(sig) & (sig > 0)
        zr.extend((SL[ok] / sig[ok]).tolist())
        for row in st[k + "__SL_sh"]:
            ok2 = vb & np.isfinite(row) & np.isfinite(sig) & (sig > 0)
            zs.extend((row[ok2] / sig[ok2]).tolist())
    zr, zs = np.abs(np.array(zr)), np.abs(np.array(zs))
    q = lambda a, p: float(np.nanpercentile(a, p))

    m["med_SE"] = [float(np.nanmedian(st[f"{int(r.prog)}_{r.filt}_{r.det}__SE"][st[f"{int(r.prog)}_{r.filt}_{r.det}__valid_b"]]))
                   for r in m.itertuples()]
    m["colrow"] = m["stepRMS"] / m["rowStepRMS"]
    m["ratio"] = m["stepRMS"] / m["shuf_med"]
    top = m.sort_values("ratio", ascending=False)
    g1 = int(m["gate1"].sum()); g2 = int(m["gate2"].sum()); g3 = int(m["gate3"].sum()); g4 = int(m["gate4"].sum())
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    n_conf = int(dm["confirmed"].sum()) if len(dm) and "confirmed" in dm else 0
    med_rms = float(m["stepRMS"].median()); med_floor = float(m["shuf_med"].median())
    med_se = float(m["med_SE"].median()); med_colrow = float(np.nanmedian(m["colrow"]))
    med_rsplit = float(m["r_split"].median()); med_rsp95 = float(m["r_split_sh_p95"].median())
    med_rrep = float(m["r_repeat"].median())
    floor_lo = float((2 * m["shuf_med"]).min()); floor_hi = float((2 * m["shuf_med"]).max())
    floor_med = float((2 * m["shuf_med"]).median())
    se_lo = float(m["med_SE"].min()); se_hi = float(m["med_SE"].max())
    n_near = int(cen["near_miss"].sum())
    sp_groups = cen[cen["verdict"] == "STEP-PATTERN"].sort_values(["filt", "det"])
    sp_str = ", ".join(f"{r.filt} {r.det}" for r in sp_groups.itertuples()) or "none"
    t1 = top.iloc[0]; t2 = top.iloc[1] if len(top) > 1 else t1
    # shuffle FP tally (recompute identically to census end)
    fp1 = fp2 = nsh = 0
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        s = st[k + "__stepRMS_sh"]; sr = st[k + "__r_split_sh"]
        ok = np.isfinite(s)
        fp1 += int((s[ok] > 2 * r.shuf_med).sum())
        fp2 += int((sr[ok] > r.r_split_sh_p95).sum())
        nsh += int(ok.sum())

    # ---------- tables.txt
    T = []
    T.append(f"### per-group sensitivity ({len(m)} measurable of {len(cen)} groups; 1007skyflat A8 quoted for F062 wfi01 only)")
    t = m[["filt", "det", "n_units", "n_bound", "stepRMS", "shuf_med", "med_SE", "r_split",
           "r_split_sh_p95", "r_repeat", "rowStepRMS", "colrow", "stepRMS_bright",
           "r_split_bright", "bright_measurable", "r_xdet", "r_xfilt", "ratio",
           "max_abs_SL", "max_boundary", "gate1", "gate2", "gate3", "gate4",
           "near_miss", "verdict", "classification", "flag_filter_common"]].copy()
    T.append(t.to_string(index=False))
    T.append("")
    T.append("### grid per-boundary steps SL(c) +- SE(c) and sigma_shuffle(c), all measurable groups (c = channel c | c+1)")
    T.append("filt det boundary SL SE sigma_sh")
    for r in m.itertuples():
        k = f"{int(r.prog)}_{r.filt}_{r.det}"
        SL, SE, SIG, vb = st[k + "__SL"], st[k + "__SE"], st[k + "__sigma_sh"], st[k + "__valid_b"]
        for c in range(31):
            T.append(f"{r.filt} {r.det} {c} {fmt(SL[c])} {fmt(SE[c])} {fmt(SIG[c])}")
    T.append("")
    T.append("### Stage-B pixel stage (pointing-mean rows; mode and selection in pixel_report.txt)")
    T.append(pd.read_csv(f"{W}/pixel_stage.csv").to_string(index=False))
    T.append("")
    T.append("### Stage-B per-boundary steps (pixel, pointing-mean over 4 pointings; boundary c = channel c | c+1)")
    T.append("group boundary SL_pix SE_pix g gshift SL_grid")
    for key in px.files:
        if not key.endswith("__SL_pix"):
            continue
        base = key[:-len("__SL_pix")]
        for c in range(31):
            T.append(f"{base} {c} {fmt(px[key][c])} {fmt(px[base+'__SE_pix'][c])} "
                     f"{fmt(px[base+'__g'][c])} {fmt(px[base+'__gshift'][c])} {fmt(px[base+'__SL_grid'][c])}")
    T.append("")
    T.append("### planted recovery, grid stage (frozen PASS rules)")
    T.append(pg.to_string(index=False))
    T.append("")
    T.append("### planted recovery, pixel stage (planted-proof frame; differential)")
    T.append(pp.to_string())
    T.append("")
    T.append("### pooled per-boundary |SL/sigma_shuffle| (all measurable groups)")
    T.append(f"real: n {len(zr)}, p50 {q(zr,50):.3f}, p95 {q(zr,95):.3f}, p99 {q(zr,99):.3f}, max {zr.max():.3f}")
    T.append(f"shuffle: n {len(zs)}, p50 {q(zs,50):.3f}, p95 {q(zs,95):.3f}, p99 {q(zs,99):.3f}, max {zs.max():.3f}")
    T.append(f"real |z|>3: {int((zr>3).sum())} of {len(zr)} vs shuffle-rate expectation {len(zr)*(zs>3).mean():.1f}; "
             f"|z|>4: {int((zr>4).sum())} vs {len(zr)*(zs>4).mean():.1f}")
    T.append("")
    T.append(f"### shuffle false-positive tally (20 realisations x {len(m)} measurable groups)")
    T.append(f"gate1 (amplitude > 2x own shuffle median): {fp1} of {nsh}; "
             f"gate2 (r_split > own p95): {fp2} of {nsh} (the p95 self-consistency rate)")
    T.append("")
    T.append("### controls summary (verbatim)")
    T.append(open(f"{W}/controls_summary.txt").read())
    open(f"{E}/tables.txt", "w").write("\n".join(T) + "\n")
    for f in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
        shutil.copy(f"{W}/{f}", f"{E}/assets/{f}")

    # Stage-B group summary strings
    sb_lines = []
    for (prog_, filt_, det_), w in dm.iterrows():
        sb_lines.append(
            f"{filt_} {det_}: corr_grid {w['gate1']:.3f} ({'PASS' if w['gate1_pass'] else 'FAIL'}), "
            f"g/gshift {w['stepRMS_g']/w['stepRMS_gshift']:.2f} ({'PASS' if w['gate2_pass'] else 'FAIL'}), "
            f"pix/rot90 {w['stepRMS_pix']/w['stepRMS_rot90']:.2f} ({'PASS' if w['gate3_pass'] else 'FAIL'}), "
            f"pix/fake64 {w['stepRMS_pix']/w['stepRMS_fake64']:.2f} ({'PASS' if w['gate4_pass'] else 'FAIL'}), "
            f"r_rot180 {w['r_rot180']:.3f}, confirmed {bool(w['confirmed'])}")
    sb_str = "; ".join(sb_lines) if sb_lines else "none"

    top_str = (f"{t1.filt} {t1.det} (stepRMS {t1.stepRMS*1e3:.2f} x1e-3 = {t1.ratio:.2f}x floor, "
               f"r_split {t1.r_split:+.3f}, r_repeat {t1.r_repeat:+.3f}, col/row {t1.colrow:.2f}, "
               f"gates {int(t1.gate1)}{int(t1.gate2)}{int(t1.gate3)}{int(t1.gate4)}) and "
               f"{t2.filt} {t2.det} ({t2.ratio:.2f}x floor, r_split {t2.r_split:+.3f}, r_repeat {t2.r_repeat:+.3f})")

    if n_sp == 0:
        result_txt = (
            "RESULT: a quantified NULL for pointing-reproducible channel-pinned segment steps. "
            f"0 of {len(m)} measurable groups pass all four frozen gates (amplitude above 2x the "
            f"block-shuffle floor: {g1} groups; pointing-split reproducibility r_split>=0.5 and "
            f"> shuffle p95: {g2}; column-axis dominance stepRMS>=1.5x the row-axis control: {g3}; "
            f"bright-mask dilation consistency: {g4}); {n_near} near-misses (pass gates 1+2+3 with "
            "the bright variant unmeasurable, failing gate 4). "
        )
    else:
        result_txt = (
            f"RESULT: {n_sp} group(s) pass all four frozen gates: {sp_str}. "
            f"Gate singles among measurable: amplitude {g1}, pointing reproducibility {g2}, "
            f"column-dominance {g3}, bright-dilation {g4}; {n_near} near-misses. "
        )

    claim = (
        "Per-amplifier readout-segment LEVEL STEPS are censused in Roman commissioning program 1007 "
        "(single night 2026-11-14/15; 64 sampled exposures = 8 filters x 4 pointings [0,5,11,16] of 17 "
        "x co-pointed repeats 2 and 3; 1152 detector-exposures; 144 (filter,detector) groups, all 18 "
        "WFI detectors) from masked L2 cal pixels, in rules frozen 2026-12-14 before any segment "
        "statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not "
        "assumed: the romancal 1.2.0 refpix module vendored in the project (REF=4, CHAN_WIDTH=128, "
        "the number of columns in a channel (detector amplifier), N_DETECT_CHAN=32), the L2 "
        "data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the "
        "readout-geometry precedent in the project vetting code: each detector is read through 32 "
        "segments of 128 raw columns, segment c spanning science columns [128c-4, 128c+123], with 31 "
        "internal boundaries at x=128c+124. The frozen sample reuses this field's published sky-flat "
        "grid set READ-ONLY (muse_1007skyflat) after a pilot that reproduces its published near-pass "
        "values for F062 wfi01 (A8 and r_split within frozen tolerances). SINGLE-NIGHT LIMIT (stated "
        "wherever the result is quoted): cross-night reproducibility cannot be tested; the primary "
        "split is the POINTING split (early pointings [0,5] vs late [11,16], the chronological half "
        "split), not a date split, and detector-vs-sky attribution rests on the pointing changes "
        "between visits (per-filter roll span about 0.34 deg; whole-sample roll span 0.78 deg), not "
        "on large roll changes; the co-pointed repeat split (repeat 2 vs repeat 3) is reported as a "
        "descriptive diagnostic only and cannot by itself separate detector-fixed from sky-fixed "
        "structure. " + result_txt +
        f"The highest-amplitude groups are {top_str}. LIMITS: the median segment-scale column-step "
        f"amplitude is {med_rms*1e3:.2f} x1e-3 fractional against a shuffle floor of "
        f"{med_floor*1e3:.2f} x1e-3; the per-group detection floor (2x shuffle median stepRMS) ranges "
        f"{floor_lo*1e3:.2f} to {floor_hi*1e3:.2f} x1e-3 (median {floor_med*1e3:.2f}) and the median "
        f"per-boundary 1-sigma pointing-scatter uncertainty {se_lo*1e3:.2f} to {se_hi*1e3:.2f} x1e-3; "
        f"{fp1} of {nsh} shuffle realisations pass the amplitude gate. Real masked-sky column "
        f"profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary "
        f"|step/sigma_shuffle| > 3 in {int((zr>3).sum())} of {len(zr)} boundary measurements vs "
        f"{len(zr)*(zs>3).mean():.1f} expected under block shuffles; real p99 {q(zr,99):.2f} vs "
        f"shuffle p99 {q(zs,99):.2f}) - consistent with the detector-frame 2D residual patterns "
        "muse_1007skyflat already measured for this field (0 of 144 reproducible there), which this "
        "entry does NOT re-measure. Pixel-level verification with exact segment geometry (fresh L2 "
        "range reads of the first exposure of each pointing of the frozen Stage-B groups, identical "
        "frozen primary mask): " + sb_str + f". PIXEL-CONFIRMED-CHANNEL-PINNED groups: {n_conf}. "
        "PLANTED recovery passes at both stages (grid: alternating channel pattern and single-channel "
        "pedestal through the identical pipeline, null plant zero; pixel, differential: alternating, "
        f"isolated-step at the correct boundary, and fake-boundary specificity - read the exact "
        f"values in tables.txt; grid corr {float(pg.iloc[0]['corr']):.3f} ratio {float(pg.iloc[0]['rms_ratio']):.3f}, "
        f"pixel P1 corr {float(pp.P1_corr):.3f} ratio {float(pp.P1_stepRMS_ratio):.3f}, fake-pinned "
        f"suppression {float(pp.P2_true_stepRMS_over_planted):.3f}). Fake-boundary controls: shifted "
        "segment grids (Delta=32 reported as a robustness diagnostic with its predicted median "
        "degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated "
        "row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. "
        "No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, "
        "reference-pixel correction, flat error) is attributed beyond the named controls; this is an "
        "instrument-product measurement and its stated sensitivity."
    )
    assert '"' not in claim

    sr = [
        ("Sample measured", f"{len(cen)} (filter,detector) groups; {len(m)} measurable, {len(cen)-len(m)} unmeasurable",
         "1152 detector-exposures reused read-only from the muse_1007skyflat grids (64 exposures = 8 filters x pointings [0,5,11,16] x repeats 2,3; single night 2026-11-14/15; all 18 detectors, all OK); 0 new frames at the census stage; Stage-B frames range-read in memory only"),
        ("Groups passing ALL frozen gates", f"{n_sp} of {len(m)} measurable",
         "frozen gates (identical numbers to muse_kepgain): amplitude > 2x block-shuffle floor; pointing-split r_split >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; bright-mask dilation consistency"),
        ("Gate singles among measurable", f"amplitude {g1}, pointing-reproducibility {g2}, column-dominance {g3}, bright-dilation {g4}",
         f"near-misses (pass 1+2+3, bright variant unmeasurable): {n_near}"),
        ("STEP-PATTERN groups", sp_str,
         "classification (detector-specific vs field-common vs unresolved) and filter-common flag in tables.txt; frozen thresholds unchanged after results"),
        ("Highest-amplitude groups", top_str,
         "closest groups fail at least one frozen gate as listed; no threshold widened after results"),
        ("Median column-step amplitude", f"{med_rms:.3e} fractional (segment-scale post-plane step RMS)",
         f"vs block-shuffle floor {med_floor:.3e}; median col/row ratio {med_colrow:.2f}; median r_split {med_rsplit:+.3f} vs shuffle p95 {med_rsp95:.3f}; median r_repeat (co-pointed diagnostic) {med_rrep:+.3f}; median per-boundary 1-sigma pointing-scatter SE {med_se:.3e}"),
        ("Per-group detection floors", f"2x shuffle median stepRMS {floor_lo*1e3:.2f} to {floor_hi*1e3:.2f} x1e-3 (median {floor_med*1e3:.2f})",
         f"median per-boundary SE {se_lo*1e3:.2f} to {se_hi*1e3:.2f} x1e-3; these are the upper limits on any pointing-reproducible channel-pinned per-segment step in this single-night sample at 128-px channel granularity"),
        ("Shuffle false positives", f"{fp1} of {nsh} realisations pass the amplitude gate",
         f"20 realisations per measurable group, plane refitted per realisation; {fp2} of {nsh} exceed their own r_split p95 (the 5 percent self-consistency rate of a p95)"),
        ("Pooled per-boundary significance", f"real |z|>3 in {int((zr>3).sum())} of {len(zr)} vs {len(zr)*(zs>3).mean():.1f} expected",
         f"z = pointing-mean step / shuffle sigma; real p99 {q(zr,99):.2f} vs shuffle p99 {q(zs,99):.2f}; real fine-scale column texture exists (consistent with the muse_1007skyflat 2D patterns) but is not shown to be channel-pinned"),
        ("Pixel-stage groups", f"{n_conf} PIXEL-CONFIRMED of {len(dm)} Stage-B groups",
         sb_str),
        ("muse_1007skyflat comparison (quoted, not re-measured)", f"F062 wfi01 A8 {KS_F062W01_A8:.2f} x1e-3, r_split {KS_F062W01_RSPLIT:.3f} (their near-pass; 0 of 144 reproducible there)",
         "the segment decomposition measured here tests whether this field's detector-level structure is organized by readout segment; that entry's values are quoted, not re-measured (pilot mechanics only)"),
        ("Planted recovery", "ALL PASS (grid + pixel; see tables.txt for exact values)",
         f"grid alternating corr {float(pg.iloc[0]['corr']):.3f} ratio {float(pg.iloc[0]['rms_ratio']):.3f}; pixel differential alternating corr {float(pp.P1_corr):.3f} ratio {float(pp.P1_stepRMS_ratio):.3f}, isolated step {float(pp.P3_SL15_ratio):.3f} at boundary 15, fake-boundary-pinned plant suppressed to {float(pp.P2_true_stepRMS_over_planted):.3f}"),
        ("Pilot (reuse validation)", "PASS (frozen tolerances)",
         "reproduces muse_1007skyflat F062 wfi01 published A8 and r_split from the same stored grids with their exact aggregation (see pilot_report.txt via tables/code)"),
        ("Segment geometry source", "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + project readout precedent",
         "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 reported per Stage-B group)"),
        ("Single-night splits (stated limit)", "pointing split [0,5] vs [11,16] primary; repeat split descriptive",
         "program 1007 sampled here is one night (2026-11-14/15); cross-night reproducibility cannot be tested; roll span 0.78 deg whole sample, about 0.34 deg per filter"),
    ]

    code = ["RULES.md", "run_all.sh", "run_gated.sh", "gain1007_lib.py", "l3io.py",
            "00_pilot.py", "01_census.py", "02_planted_grid.py", "03_pixel.py",
            "04_summary.py", "05_make_entry.py"]
    labels = {
        "RULES.md": "Frozen rules (dated 2026-12-14T15:57Z, before any segment statistic); gates identical to muse_kepgain; single-night pointing splits stated",
        "run_all.sh": "Commands in order (gated)",
        "run_gated.sh": "Load-gated single-worker launcher (load<40, never >=48, nice19 ionice3, thread vars=1)",
        "gain1007_lib.py": "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, shuffle null) shared by census and planted runs",
        "l3io.py": "HTTP range-read helper for public-bucket ASDF arrays (copy)",
        "00_pilot.py": "Pilot reproducing muse_1007skyflat F062 wfi01 published statistics from the same grids (frozen PASS rule)",
        "01_census.py": "Stage A census on the reused muse_1007skyflat grids: both axes, bright variant, C1 shuffle null (20 realisations per measurable group), cross-detector and cross-filter correlations, r_repeat diagnostic, frozen gates, leave-one-detector-out",
        "02_planted_grid.py": "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline",
        "03_pixel.py": "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3",
        "04_summary.py": "Headline tables and figures",
        "05_make_entry.py": "This entry generator",
    }
    repro_files = "".join(
        f'    - path: findings/code/{ID}/{c}\n      label: "{labels[c]}"\n' for c in code)
    repro_files += (
        f'    - path: findings/code/{ID}/tables.txt\n'
        '      label: "Concatenated tables (per-group sensitivity, per-boundary steps with SE and sigma_shuffle for all measurable groups, pixel-stage rows and per-boundary steps, planted grid+pixel, pooled z quantiles, shuffle false-positive tally, controls summary)"\n'
        f'    - path: findings/assets/{ID}/fig_census.png\n'
        '      label: "Census overview - amplitude vs shuffle floor with the 2x gate; pointing-split r and co-pointed repeat r vs shuffled p95 with the 0.5 gate"\n'
        f'    - path: findings/assets/{ID}/fig_fallback.png\n'
        '      label: "Stage-B groups - pixel vs grid per-boundary steps with uncertainties; boundary steps g vs the +64-px shifted (fake) windows gshift"\n'
        f'    - path: findings/assets/{ID}/fig_zdist.png\n'
        '      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"\n')

    # viewer series: group index in sorted (filt,det) order
    pts_real = "".join(f"        - [{i+1}, {round(1e3*r.stepRMS,3)}]\n"
                       for i, r in enumerate(m.itertuples()))
    pts_floor = "".join(f"        - [{i+1}, {round(2e3*r.shuf_med,3)}]\n"
                        for i, r in enumerate(m.itertuples()))

    idents = []
    for r in sp_groups.itertuples():
        idents.append(f"- Roman WFI 1007 {r.filt} {r.det} readout-segment steps (STEP-PATTERN)")
    for bl in dm.index.tolist():
        idents.append(f"- Roman WFI 1007 {bl[1]} {bl[2]} readout-segment steps (pixel stage)")
    idents.append(f"- Roman WFI 1007 segment-step census ({len(m)} measurable groups, single night)")
    idents = list(dict.fromkeys(idents))[:8]

    SHORT = "Per-amplifier segment level steps in program 1007 single-night residuals - census and limits"
    assert len(SHORT) <= 120, len(SHORT)

    md = f'''---
id: {ID}
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1007 (single night) - census and limits"
short_description: "{SHORT}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: readout-segment-level-step-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig_census.png
    label: "A: segment-step amplitude vs block-shuffle floor (144 groups). B: pointing-split r and co-pointed repeat r vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per measurable (filter,detector) group in program 1007; the dashed line is the frozen 2x gate. (B) Pointing-split reproducibility r_split (grey, early [0,5] vs late [11,16] pointings) and the co-pointed repeat diagnostic r_repeat (orange) against the shuffled p95; the dashed line is the frozen r>=0.5 gate. Program 1007 here is a single night, so the split is a pointing split, not a date split."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{chr(10).join(idents)}
summary_rows:
{"".join(f'  - label: "{a}"' + chr(10) + f'    value: "{b}"' + chr(10) + f'    dim: "{c}"' + chr(10) for a, b, c in sr)}credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007 (single night 2026-11-14/15)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-group segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, measured on the reused muse_1007skyflat grids"
  plot:
    mode: points
    x_label: "group index in sorted (filter,detector) order (1 = F062 wfi01 ... {len(m)} = last measurable group)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
{pts_real}    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
{pts_floor}reproduce:
  command: "sh code/muse_1007gain/run_all.sh"
  files:
{repro_files}  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only); the muse_1007skyflat entry stored 128-px block grids (1152 detector-exposures of program 1007) reused read-only after an exact-reproduction pilot; grids are rebuilt by that entry staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex index on disk (1003 findings, commit 6811e07d), per-program query for 1007, the findings corpus and the project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:57Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1007 -
distinct from this field's whole-detector 2D patterns
(muse_1007skyflat; arcmin-scale maps; quoted here, never re-measured
for any claim), the noise covariance of the readnoise family
(spatial bands, explicitly never amplifiers), the crosstalk electrical
ghost coefficients (same channel geometry, pair coupling not level
offsets), the PR1054/PR921 plane and level terms (removed before the
steps are formed), and the PR1076 multiplicative star flat. The segment
geometry is SOURCED on disk (romancal 1.2.0 refpix module: REF=4,
CHAN_WIDTH=128; the L2 product audit border_ref_pix_left
[nread,4096,4] and amp33 [nread,4096,128]; project readout precedent):
segment c = science columns [128c-4, 128c+123], boundaries at
x=128c+124. A 128-px block column of the reused grids contains 124 px
of one channel and 4 px of the next (96.875 percent purity); the
planted tests calibrate the resulting step recovery. SINGLE-NIGHT
SPLITS (stated): program 1007 in this sample is one night
(2026-11-14/15); the primary reproducibility split is therefore the
pointing split (early pointings [0,5] vs late [11,16] of the 4 selected
pointings per filter), the co-pointed repeat split (repeat 2 vs
repeat 3, sky and detector both fixed) is a descriptive diagnostic
only, roll span is 0.78 deg over the whole sample (about 0.34 deg per
filter) so detector-vs-sky separation rests on pointing changes, and
cross-night reproducibility cannot be tested. Stage A reuses all 1152
muse_1007skyflat grids read-only; Stage B range-reads the first
exposure of each pointing of the Stage-B groups (in-memory only). The
frozen gates are identical in number to muse_kepgain (Kepler tile
1087); the muse_deepgain Amendments B1/B2/B3 mechanics (exact fake-grid
medians, Delta=32 median degeneracy with gate 4 on Delta=64,
differential pixel plants) are adopted and dated in RULES.md; no
frozen threshold was widened after any result.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 144 frozen (filter,detector) groups:
{len(m)} measurable, {n_sp} STEP-PATTERN (pass all four frozen gates),
{n_near} near-misses. Gate singles among measurable: amplitude {g1},
pointing-reproducibility {g2}, column-dominance {g3}, bright-dilation
{g4}. Median column-step amplitude {med_rms:.3e} fractional vs shuffle
floor {med_floor:.3e}; median col/row ratio {med_colrow:.2f}; median
r_split {med_rsplit:+.3f} vs shuffle p95 {med_rsp95:.3f}; median
r_repeat {med_rrep:+.3f}; per-group detection floors (2x shuffle
median) {floor_lo*1e3:.2f} x1e-3 to {floor_hi*1e3:.2f} x1e-3 (median
{floor_med*1e3:.2f}) and median per-boundary 1-sigma pointing-scatter
SE {se_lo*1e3:.2f} x1e-3 to {se_hi*1e3:.2f} x1e-3 are the upper limits
on any pointing-reproducible channel-pinned per-segment step at
128-px channel granularity in this single-night sample. {fp1} of {nsh}
shuffle realisations pass the amplitude gate. Real fine-scale column
structure above the shuffle floor exists (pooled
|step/sigma_shuffle| > 3 in {int((zr>3).sum())} of {len(zr)} boundary
measurements vs {len(zr)*(zs>3).mean():.1f} expected under shuffles),
consistent with the muse_1007skyflat 2D patterns; the targeted
pixel-level measurements with exact geometry are: {sb_str}. Full
per-group and per-boundary tables are in tables.txt; muse_1007skyflat's
F062 wfi01 near-pass A8 {KS_F062W01_A8:.2f} x1e-3 and r_split
{KS_F062W01_RSPLIT:.3f} are QUOTED, not re-measured (pilot mechanics
only: that entry had 0 of 144 reproducible patterns).

## Controls
C1 block-shuffle null per measurable group (20 realisations, plane
refitted, seed includes the realisation index; {fp1}/{nsh} pass the
amplitude gate, {fp2}/{nsh} exceed their own r_split p95 = the expected
p95 self-consistency rate); fake boundaries - shifted segment grids at
Delta=32 (reported robustness diagnostic with the predicted median
degeneracy) and Delta=64 (gated), +64-px shifted fine-profile windows
gshift vs the true-boundary windows g, 90-degree-rotated row segments
(no real boundaries on that axis), 180-degree reversed-channel
diagnostic; detector-split (census is per (filter,detector);
cross-detector step-vector correlations r_xdet per group;
leave-one-detector-out count range in tables.txt); filter-split
(r_xfilt per group, reported; single-night sample spans 8 filters);
pointing-split (r_split primary: early [0,5] vs late [11,16] pointings)
+ co-pointed repeat-split diagnostic r_repeat (repeat 2 vs repeat 3;
sky and detector both fixed, descriptive only) + per-pointing step
vectors in the step store; bright-mask dilation variant (Gb) per
group; planted recovery at both stages including the fake-boundary
specificity plant.

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-pointing aggregate measurement; bounded by 128-px block
  medians over >=1000 px, two 5-sigma clips and the bright-mask
  dilation variant; no single-exposure feature is claimed).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the
  pointing-split and column-dominance gates to affect the claim).
- Cross-night reproducibility: CANNOT be tested - the sampled program
  1007 exposures are a single night (2026-11-14/15). Detector-vs-sky
  separation rests on pointing changes only (roll span 0.78 deg whole
  sample); the repeat split alone cannot separate them.
- Only 64 of the 544 population exposures are analysed (the frozen
  muse_1007skyflat sample: pointings [0,5,11,16] x repeats 2,3 per
  filter); the population is the sampling frame and the stated
  sensitivity is for this sample. L3 coadd pixels not measured
  (detector attribution is lost in resampled coadds); other fields
  (deep fields, bulge, Kepler tile, M13 - covered by the COMPLETE
  gain siblings) are out of scope and untouched.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
'''
    open(f"{E}/{ID}.md", "w").write(md)
    print(f"entry written: {E}/{ID}.md ({os.path.getsize(f'{E}/{ID}.md')} bytes)")
    print(f"tables.txt {os.path.getsize(f'{E}/tables.txt')} bytes")


if __name__ == "__main__":
    main()
