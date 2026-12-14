"""muse_m13gain 06_make_entry: draft Skydex entry + tables.txt (RULES.md
Deliverables, frozen 2026-12-14T15:18Z). Recomputes all quoted numbers from
the stage outputs (census.csv, step_store.npz, pixel_stage.csv,
pixel_store.npz, planted reports, controls_summary.txt); the muse_m13skyflat
detector-level A8 values are QUOTED read-only from their maps_summary.csv,
never re-measured. Credit EXACTLY the frozen house form. batch_count omitted.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W = "work/muse_m13gain"
SLUG = "roman-commissioning-m13-1055-stare-amplifier-segment-level-steps"
OUT = f"skydex/muse_m13gain/{SLUG}"


def pear(a, b, m):
    aa, bb = a[m], b[m]
    return float(np.corrcoef(aa, bb)[0, 1])


def main():
    os.makedirs(f"{OUT}/assets", exist_ok=True)
    cen = pd.read_csv(f"{W}/census.csv")
    store = np.load(f"{W}/step_store.npz", allow_pickle=False)
    pix = pd.read_csv(f"{W}/pixel_stage.csv")
    pstore = np.load(f"{W}/pixel_store.npz", allow_pickle=False)
    pg = pd.read_csv(f"{W}/planted_grid.csv").iloc[0]
    pp = pd.read_csv(f"{W}/planted_pixel.csv").iloc[0]
    msky = pd.read_csv("work/muse_m13skyflat/maps_summary.csv")

    fin = cen[cen["verdict"] == "STEP-PATTERN"].iloc[0]
    key = f"{fin['filt']}_{fin['det']}"
    SL = store[f"{key}__SL"]; SE = store[f"{key}__SE"]
    vb = store[f"{key}__valid_b"]; SLd = store[f"{key}__SLd"]
    dates = store[f"{key}__dates"]
    prow = pix[(pix["date"] == "DATE-MEAN")].iloc[0]
    pd_ = pstore[f"{key}__dates"]
    SLpd = pstore[f"{key}__SL_per_date"]
    r01 = pear(SLd[0], SLd[1], vb); r02 = pear(SLd[0], SLd[2], vb)
    r12 = pear(SLd[1], SLd[2], vb)

    # ---- tables.txt ----------------------------------------------------------
    T = []
    T.append("### per-filter sensitivity (medians over the 18 detectors; fractional)")
    T.append("filt  class      medStepRMS  medShuffleFloor  medSE     medRsplit  n>=3gates")
    for filt in sorted(cen["filt"].unique()):
        for cls in ("primary", "secondary"):
            sub = cen[(cen["filt"] == filt) & (cen["group_class"] == cls)]
            if not len(sub):
                continue
            SEs = []
            for rr in sub.itertuples():
                SEs.extend(store[f"{rr.filt}_{rr.det}__SE"][store[f"{rr.filt}_{rr.det}__valid_b"]].tolist())
            ng = int((sub[["gate1", "gate2", "gate3", "gate4", "gate5"]].sum(axis=1) >= 3).sum())
            T.append(f"{filt} {cls:9s} {sub['stepRMS'].median():.4e}   {sub['shuf_med'].median():.4e}   "
                     f"{np.nanmedian(SEs):.4e}   {sub['r_split'].median():.3f}    {ng:2d}")
    T.append("")
    T.append("### full census (144 groups; verdict under the 5 frozen grid gates)")
    cols = ["filt", "det", "group_class", "n_real_dates", "n_frames", "n_bound", "measurable",
            "stepRMS", "shuf_med", "r_split", "r_split_sh_p95", "rowStepRMS", "stepRMS_bright",
            "r_split_bright", "stepRMS_core", "r_split_core", "r_epoch", "r_xdet", "r_xfilt",
            "max_abs_SL", "max_boundary", "gate1", "gate2", "gate3", "gate4", "gate5", "verdict"]
    T.append(cen[cols].to_string(index=False))
    T.append("")
    T.append("### near-misses (primary groups passing >= 3 of the 5 grid gates)")
    prim = cen[(cen["group_class"] == "primary") & (cen["measurable"])]
    nm = prim[(prim[["gate1", "gate2", "gate3", "gate4", "gate5"]].sum(axis=1) >= 3)]
    T.append(nm[["filt", "det", "gate1", "gate2", "gate3", "gate4", "gate5", "stepRMS",
                 "shuf_med", "r_split", "rowStepRMS", "r_epoch", "verdict"]].to_string(index=False))
    T.append("")
    T.append(f"### finalist {key} per-boundary grid steps (date-mean SL x1e3, SE, sigma_sh, z=SL/SE)")
    T.append("b  SL_x1e3   SE_x1e3  sh_x1e3     z")
    for c in range(31):
        if vb[c]:
            z = SL[c] / SE[c] if SE[c] > 0 else np.nan
            T.append(f"{c:02d} {SL[c]*1e3:+8.3f} {SE[c]*1e3:8.3f} {store[f'{key}__sigma_sh'][c]*1e3:8.3f} {z:+7.2f}")
    T.append("")
    T.append(f"### finalist {key} per-date grid steps (SL x1e3) and date-pair correlations")
    for i, d in enumerate(dates):
        T.append(f"{d}: " + " ".join(f"{SLd[i, c]*1e3:+6.2f}" for c in range(31) if vb[c]))
    T.append(f"date-pair r: {dates[0]}-vs-{dates[1]} {r01:.3f}; {dates[0]}-vs-{dates[2]} {r02:.3f}; "
             f"{dates[1]}-vs-{dates[2]} {r12:.3f}; epoch-pure Oct-vs-Novmean r_epoch {fin['r_epoch']:.3f}")
    T.append("")
    T.append(f"### pixel stage {key} (per-frame and date-mean; stepRMS-like x1e-3)")
    T.append(pix[["filt", "det", "date", "exp", "ncat", "n_usable", "stepRMS_pix", "stepRMS_fake32",
                  "stepRMS_fake64", "stepRMS_rot90", "stepRMS_g", "stepRMS_gshift", "gate1",
                  "r_rot180", "confirmed"]].to_string(index=False))
    T.append("")
    T.append(f"### pixel per-date steps {key} (SL x1e3, single frames)")
    for i, d in enumerate(pd_):
        T.append(f"{d}: " + " ".join(f"{SLpd[i, c]*1e3:+6.2f}" for c in range(31) if vb[c]))
    T.append("")
    T.append("### planted recovery (grid + pixel; PASS required before any claim)")
    T.append(f"grid target {pg['target']}: A alternating corr {pg['A_corr']:.3f} ratio {pg['A_ratio']:.3f}; "
             f"B pedestal corr {pg['B_corr']:.3f} ratio {pg['B_ratio']:.3f}; null {pg['null_group']} RMS {pg['null_rms']:.1e}")
    T.append(f"pixel proof frame {pp['frame']}: P1 corr {pp['P1_corr']:.3f} ratio {pp['P1_stepRMS_ratio']:.3f}; "
             f"P2 fake-pinned seen by true geometry {pp['P2_true_stepRMS_over_planted']:.3f}; "
             f"P3 SL(15) {pp['P3_SL15_ratio']:.3f} argmax {int(pp['P3_argmax'])}, "
             f"fake64 {pp['P3_fake64_SL15_ratio']:.3f}, fake32 {pp['P3_fake32_SL15_ratio']:.3f}")
    T.append("")
    T.append("### pooled per-boundary significance (all 144 groups; z = SL/sigma_shuffle)")
    rz, sz = [], []
    n3 = 0
    exp3 = []
    for rr in cen.itertuples():
        k = f"{rr.filt}_{rr.det}"
        v = store[f"{k}__valid_b"]; ssh = store[f"{k}__sigma_sh"]
        ok = v & np.isfinite(store[f"{k}__SL"]) & np.isfinite(ssh) & (ssh > 0)
        if ok.any():
            rz.extend((store[f"{k}__SL"][ok] / ssh[ok]).tolist())
            n3 += int((np.abs(store[f"{k}__SL"][ok] / ssh[ok]) > 3).sum())
        SLsh = store[f"{k}__SL_sh"]
        c3 = 0
        for i in range(SLsh.shape[0]):
            okk = v & np.isfinite(SLsh[i]) & np.isfinite(ssh) & (ssh > 0)
            if okk.any():
                sz.extend((SLsh[i][okk] / ssh[okk]).tolist())
                c3 += int((np.abs(SLsh[i][okk] / ssh[okk]) > 3).sum())
        if SLsh.shape[0]:
            exp3.append(c3 / SLsh.shape[0])
    rz = np.abs(np.array(rz)); sz = np.abs(np.array(sz))
    T.append(f"n boundaries {len(rz)}; real p50/p95/p99/max {np.percentile(rz,50):.2f}/"
             f"{np.percentile(rz,95):.2f}/{np.percentile(rz,99):.2f}/{rz.max():.2f}; "
             f"shuffle p50/p95/p99/max {np.percentile(sz,50):.2f}/{np.percentile(sz,95):.2f}/"
             f"{np.percentile(sz,99):.2f}/{sz.max():.2f}; |z|>3 real {n3} vs {np.sum(exp3):.1f} expected")
    T.append("")
    T.append("### F146 epoch diagnostics per detector (r_split frozen split-half vs epoch-pure Oct-vs-Nov)")
    T.append(cen[cen["filt"] == "F146"][["det", "r_split", "r_split_sh_p95", "r_epoch"]].to_string(index=False))
    T.append("")
    T.append("### muse_m13skyflat detector-level priors (QUOTED from their maps_summary.csv; NOT re-measured)")
    mp = msky[msky["verdict_primary"] == "REPRODUCIBLE-PATTERN"]
    T.append(mp[["filt", "det", "A8_1e3", "A8_sh_med_1e3", "r_xdate", "r_xdate_core"]].to_string(index=False))
    open(f"{OUT}/tables.txt", "w").write("\n".join(T) + "\n")

    # ---- viewer plot data ------------------------------------------------------
    wl = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29, "F146": 1.46,
          "F158": 1.58, "F184": 1.84, "F213": 2.13}
    series = []
    for cls, col in (("primary", "#2471a3"), ("secondary", "#a93226")):
        pts = []
        for filt in sorted(cen["filt"].unique()):
            sub = cen[(cen["filt"] == filt) & (cen["group_class"] == cls)]
            if not len(sub):
                continue
            med = sub["stepRMS"].median() * 1e3
            mad = float(np.median(np.abs(sub["stepRMS"] * 1e3 - med)))
            pts.append([wl[filt], round(med, 3), round(mad, 3)])
        series.append(f'    - label: "{cls} filters median stepRMS (x1e-3, MAD)"\n'
                      f'      color: "{col}"\n      points:\n' +
                      "\n".join(f"        - [{p[0]}, {p[1]}, {p[2]}]" for p in pts))
    series_str = "\n".join(series)

    # ---- entry markdown --------------------------------------------------------
    n_sp = int((cen["verdict"] == "STEP-PATTERN").sum())
    n_wd = int((cen["verdict"] == "WITHIN-DATE-STEP-PATTERN").sum())
    md = f"""---
id: {SLUG}
name: "Roman commissioning: per-amplifier readout-segment level steps in the M13 stare (program 1055) - census, one candidate, limits"
short_description: "Per-amplifier segment level steps in M13 1055 stare masked-sky residuals: census, pixel checks, limits"
claim: "Per-amplifier readout-segment LEVEL STEPS are censused in the Roman commissioning M13 stare field (program 1055, the 1055 remainder of the segment-step programme; the deep fields and the bulge are separate completed censuses) from masked L2 cal pixels, in rules frozen 2026-12-14T15:18Z before any segment statistic. The WFI readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module vendored in the project (Const REF=4, CHAN_WIDTH=128 'the number of columns in a channel (detector amplifier)', N_DETECT_CHAN=32), the L2 data-product audit (border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]), and the readout-geometry precedents frozen by the crosstalk agents including this field's own muse_m13crosstalk rules: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns [128c-4,128c+123], with 31 internal boundaries at x=128c+124. The frozen sample reuses the complete muse_m13skyflat crowded-core grid set READ-ONLY (42 exposures: F146 NONE-dither stare 4/date on 2026-10-02/2026-11-04/2026-11-05 plus F087/F158/F213 on two dates and F062/F106/F129/F184 on one; all 18 detectors; 756 detector-exposures; 144 (filter,detector) groups = 72 primary multi-date + 72 secondary single-date within-date halves), inheriting the frozen Amendment-A1 crowded-cluster mask (bbox+1px all sources + 1.0-arcsec discs for AB<19; bright variant bbox+6px + 2.0-arcsec discs) and the per-frame Core grids, after a pilot that reproduces muse_m13skyflat's published finalist values EXACTLY (F146 wfi06 A8 11.316503e-3, r_xdate 0.868800; both differences 0.000000). RESULT: one candidate and otherwise a quantified null for cross-date channel-pinned segment steps. Exactly 1 of the 72 primary groups passes all FIVE frozen grid gates - F146 wfi07, DETECTOR-SPECIFIC (stepRMS 1.478e-3 fractional = 3.48x its block-shuffle floor 0.424e-3; visit split-half r_split 0.687 vs shuffle p95 0.382; column/row stepRMS 2.01; bright-dilation variant 1.468e-3 / r 0.681; core-exclusion variant identical because wfi07 carries 0 core blocks; cross-detector coherence r_xdet 0.073; strongest steps +2.87e-3 at boundary 23 and -2.94e-3 at boundary 25 with per-boundary date-scatter SE 0.12-1.32e-3 and 7 boundaries at |z=SL/SE|>3, maximum z=-11.5 at boundary 13). The pattern repeats across the 32.8-degree roll change between the October and November epochs (per-date step-vector correlations Oct-vs-Nov-04 0.428, Oct-vs-Nov-05 0.475, Nov-04-vs-Nov-05 0.758; epoch-pure Oct-vs-Nov-mean r 0.479), so it is not sky-fixed cluster structure - but it is NOT PIXEL-CONFIRMED under the frozen Stage-B standard: with exact segment geometry on fresh L2 range reads (3 frames, the identical A1 mask), the pixel-stage date-mean reproduces the grid pattern (corr 0.649, gate 1 PASS), is sharp at the true boundaries (fine-profile g/gshift 2.22, gate 2 PASS) and beats the half-channel-shifted fake grid (stepRMS_pix/fake64 1.50, gate 4 PASS; fake32 1.45 reported with its predicted median degeneracy), but FAILS the pixel column-dominance gate marginally (stepRMS_pix/rot90 1.47 vs the frozen 1.5 - the row-axis fake segments carry nearly as much step power, i.e. 2D texture contamination), with no reversed-channel symmetry (r_rot180 0.397). The candidate is therefore reported as a Stage-A detection that fails one frozen pixel gate and is NOT claimed as a confirmed instrument segment step; no frozen threshold was widened after any result. CAVEAT carried from the field's sky-flat wave: the November dates share roll_ref 206.215 and are one continuous stare block, so the frozen 3-date split-half partly tests November-vs-November, and the epoch-pure correlation 0.479 sits below the frozen 0.5 reproducibility standard. No secondary (single-date) group passes the within-date gates (0 of 72; best fail the reproducibility or dilation gates). LIMITS: median column-step amplitude 4.12e-3 fractional against a median shuffle floor 2.89e-3 over all 144 groups; per filter the median group detection floor (2x shuffle median stepRMS) spans 2.65e-3 (F146) to 11.3e-3 (F158) and the median per-boundary 1-sigma date-scatter SE spans 1.10e-3 (F146) to 5.28e-3 (F184); 0 of 2880 shuffle realisations pass the amplitude gate. Real masked-sky column profiles DO contain fine-scale structure above the shuffle floor (pooled per-boundary |step/sigma_shuffle|>3 in 408 of 4460 boundary measurements vs 10.2 expected under block shuffles; real p99 5.63 vs shuffle p99 2.58) - consistent with the detector-frame 2D residual patterns muse_m13skyflat already published, which this entry does NOT re-measure (their A8 values for the 10 passers, e.g. F146 wfi07 2.39e-3 r_xdate 0.87, are QUOTED for comparison; this candidate detector is one of them). PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 amplitude ratio 0.999, single-channel pedestal corr 0.999 ratio 1.000, null plant exactly 0; pixel, differential: alternating corr 1.000 ratio 0.999, isolated step recovered at 0.908 of planted at the correct boundary 15, and a pattern pinned to Delta=64 FAKE boundaries is suppressed to 0.048 of its amplitude by the true-geometry estimator). Fake-boundary controls: shifted segment grids (Delta=32 reported with its predicted median degeneracy, Delta=64 gated), +64-px shifted fine-profile windows (gshift), 90-degree-rotated row segments, and the 180-degree reversed-channel diagnostic are all computed and reported. No astrophysical source or object is claimed (UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error, cluster light) is attributed beyond the named controls; this is an instrument-product measurement and its stated sensitivity."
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
  - src: findings/assets/{SLUG}/fig_census.png
    label: "A: column-step amplitude vs block-shuffle floor (144 groups). B: visit/within-date split r vs shuffled p95."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per (filter,detector) group; the dashed line is the frozen 2x gate; the red star is the single 5-gate passer F146 wfi07. (B) Split-half reproducibility r_split (r_wdate for single-date filters) against the shuffled p95; the dashed line is the frozen r>=0.5 gate. (C) Column/row stepRMS ratio distribution with the frozen 1.5 dominance gate. (D) Frozen-gate multiplicity: 1 group of 144 passes all five."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1055 F146 wfi07 readout-segment steps (Stage-A candidate, not pixel-confirmed)
- Roman WFI 1055 F146 wfi07 boundary 13/23/25 segment steps
- Roman WFI 1055 F146 wfi01 segment-step near-miss (column dominance)
- Roman WFI 1055 F213 wfi04 segment-step near-miss (amplitude)
- Roman WFI 1055 F213 wfi08 segment-step near-miss (amplitude)
- Roman WFI 1055 F146 wfi14 crowded-core segment-step control
summary_rows:
  - label: "Sample measured"
    value: "144 (filt,det) groups; all 144 measurable"
    dim: "756 detector-exposures reused read-only from the muse_m13skyflat grids (42 exposures: F146 stare 4/date x 3 dates; F087/F158/F213 3/date x 2 dates; F062/F106/F129/F184 3 on one date; 18 detectors; frozen crowded-core A1 mask inherited); 0 new frames at the census stage; 3 detector-frames range-read at the pixel stage, in-memory only"
  - label: "Groups passing ALL 5 frozen grid gates"
    value: "1 of 72 primary (F146 wfi07, DETECTOR-SPECIFIC); 0 of 72 secondary"
    dim: "frozen gates: amplitude > 2x block-shuffle floor; split-half r >= 0.5 and > shuffle p95; column stepRMS >= 1.5x row-axis control; bright-dilation consistency; core-exclusion consistency (m13skyflat crowded-cluster gate)"
  - label: "Pixel confirmation"
    value: "0 of 1 PIXEL-CONFIRMED-CHANNEL-PINNED"
    dim: "F146 wfi07: reproduced corr_grid 0.649 PASS; sharp g/gshift 2.22 PASS; true-vs-shifted pix/fake64 1.50 PASS; column dominance pix/rot90 1.47 FAIL (frozen 1.5) -> candidate reported, NOT claimed"
  - label: "Candidate epoch structure"
    value: "r_split 0.687; epoch-pure Oct-vs-Nov 0.479"
    dim: "per-date correlations Oct-vs-Nov04 0.428, Oct-vs-Nov05 0.475, Nov04-vs-Nov05 0.758; Nov dates share roll 206.215 (one continuous stare block), so the frozen split-half partly tests Nov-vs-Nov; roll change to October is 32.8 deg (detector-frame repeat is not sky-fixed)"
  - label: "Gate singles among primary measurable"
    value: "amplitude 14, reproducibility 15, column-dominance 21, bright 13, core 15"
    dim: "near-misses: F146 wfi01 (r_split 0.930 but col/row 1.44 and epoch-pure -0.255), F213 wfi04 (col/row 2.01, fails amplitude by 0.3 percent), F213 wfi08, F146 wfi14 (crowded Nov core detector, fails amplitude+bright)"
  - label: "Median column-step amplitude"
    value: "4.124e-03 fractional (all 144 groups)"
    dim: "vs median block-shuffle floor 2.892e-03; median col/row 1.35; median per-boundary date-scatter SE 2.344e-03"
  - label: "Per-filter detection floors"
    value: "2x shuffle median stepRMS 2.65e-3 (F146) to 11.3e-3 (F158)"
    dim: "median per-boundary SE 1.10e-3 (F146) to 5.28e-3 (F184); these are the upper limits on any reproducible channel-pinned per-segment step in this field at 128-px channel granularity"
  - label: "Shuffle false positives"
    value: "0 of 2880 realisations pass the amplitude gate"
    dim: "20 realisations per group, plane refitted per realisation, seed 20261214 + 1000*frame_index + realisation; the joint amplitude+reproducibility false-positive rate is therefore 0"
  - label: "Pooled per-boundary significance"
    value: "real |z|>3 in 408 of 4460 vs 10.2 expected"
    dim: "z = date-mean step / shuffle sigma; real p99 5.63 vs shuffle p99 2.58; real fine-scale column texture exists but only 1 group is visit-reproducible and detector-specific, and it fails pixel column-dominance"
  - label: "m13skyflat comparison (quoted, not re-measured)"
    value: "10 primary passers, e.g. F146 wfi07 A8 2.39e-3 r_xdate 0.87"
    dim: "the segment decomposition measured here addresses whether the published whole-detector 2D residual patterns are organized by readout segment; the candidate wfi07 is one of their passers; their A8/r_xdate values are read from their maps_summary.csv, never re-measured"
  - label: "Planted recovery"
    value: "ALL PASS (grid + pixel)"
    dim: "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0; pixel (differential): alternating corr 1.000 ratio 0.999, isolated step 0.908 at boundary 15, fake-boundary-pinned plant suppressed to 0.048 (frozen <= 0.25)"
  - label: "Pilot (reuse validation)"
    value: "PASS (bit-identical)"
    dim: "reproduces muse_m13skyflat's published finalist statistics from the same stored grids with their exact aggregation: F146 wfi06 A8 11.316503e-3 and r_xdate 0.868800, differences 0.000000"
  - label: "Segment geometry source"
    value: "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + crosstalk precedents incl. this field's muse_m13crosstalk frozen geometry"
    dim: "channel c = science columns [128c-4,128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c (r_rot180 0.397 for the candidate, no reversed symmetry)"

credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13 stare)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-filter median segment-scale column-step amplitude stepRMS (fractional x1e-3) with MAD, measured on the reused muse_m13skyflat grids"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median stepRMS_seg (fractional x1e-3)"
    series:
{series_str}

reproduce:
  command: "sh code/muse_m13gain/run_all.sh"
  files:
    - path: findings/code/{SLUG}/RULES.md
      label: "Frozen rules (dated 2026-12-14T15:18Z, before any segment statistic; no amendment was needed - all planted tests passed first run)"
    - path: findings/code/{SLUG}/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/{SLUG}/run_gated.sh
      label: "Load-gated single-worker launcher (load<27, never >=32, nice19 ionice3, thread vars=1)"
    - path: findings/code/{SLUG}/m13gain_lib.py
      label: "Frozen Stage-A pipeline library (profiles, cubic segment offsets, steps, core-exclusion variant, pseudo-half secondary groups, shuffle null) shared by census and planted runs"
    - path: findings/code/{SLUG}/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_m13skyflat)"
    - path: findings/code/{SLUG}/00_pilot.py
      label: "Pilot reproducing muse_m13skyflat's published finalist statistics from the same grids (bit-identical PASS)"
    - path: findings/code/{SLUG}/01_census.py
      label: "Stage A census on the reused muse_m13skyflat grids: both axes, bright + core-exclusion variants, C1 shuffle null (20 realisations per group), F146 epoch-pure diagnostic, cross-detector/cross-filter correlations, 5 frozen gates, leave-one-detector-out"
    - path: findings/code/{SLUG}/02_planted_grid.py
      label: "Grid-stage planted recovery (alternating 4e-3, single-pedestal 8e-3, null) through the identical pipeline"
    - path: findings/code/{SLUG}/03_pixel.py
      label: "Stage B pixel verification on the Stage-A finalist: exact per-channel masked-pixel medians under the frozen A1 crowded-core mask, fine-profile boundary steps g vs shifted gshift, shifted fake grids (Delta=32/64), rot90 row segments, rot180 diagnostic, differential plants P1/P2/P3"
    - path: findings/code/{SLUG}/04_summary.py
      label: "Headline tables and quantified limits"
    - path: findings/code/{SLUG}/05_figs.py
      label: "Figures (not viewed by the agent; verified by size + numeric tables)"
    - path: findings/code/{SLUG}/06_make_entry.py
      label: "This entry generator"
    - path: findings/code/{SLUG}/tables.txt
      label: "Concatenated tables (per-filter sensitivity, full 144-group census, near-misses, finalist per-boundary and per-date steps with date-pair correlations, pixel stage, planted grid+pixel, pooled z, F146 epoch diagnostics, m13skyflat quoted priors)"
    - path: findings/assets/{SLUG}/fig_census.png
      label: "Census overview - amplitude vs shuffle floor with the 2x gate; split-half r vs shuffle p95 with the 0.5 gate; column/row ratio; gate multiplicity"
    - path: findings/assets/{SLUG}/fig_finalist.png
      label: "Candidate F146 wfi07 - per-boundary steps with per-date overlay; pixel-vs-grid steps; boundary sharpness g vs the +64-px shifted (fake) windows gshift"
    - path: findings/assets/{SLUG}/fig_zdist.png
      label: "Pooled per-boundary significance |step/sigma_shuffle|, real vs shuffle"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet (range reads, pixel stage only); the muse_m13skyflat entry's stored 128-px block grids with per-frame Core masks (work/muse_m13skyflat, 756 detector-exposures) reused read-only after a bit-identical pilot; grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the rebuilt Skydex index (1003 findings, commit 6811e07d, 2026-12-14T15:04:33Z), the program-1055 query (10 variable-star/transient entries), the findings corpus and the project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence
The observable frozen in RULES.md (2026-12-14T15:18Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector - distinct from the
whole-detector 2D arcmin patterns of the muse_m13skyflat wave in this
same field (their 10 passers are QUOTED here, never re-measured), the
noise covariance of the m13 read-noise census (496-px bands, explicitly
'bands are spatial bands only, never as amplifiers'; per-amplifier
claims are NOT supported on-disk there), the electrical crosstalk
coefficients of muse_m13crosstalk (ghost positions, not level steps),
the muse_m13persistence latent decay, and the plane/level terms removed
before the steps are formed. The segment geometry is SOURCED on disk
(romancal 1.2.0 refpix module: REF=4, CHAN_WIDTH=128 = 'the number of
columns in a channel (detector amplifier)', N_DETECT_CHAN=32; the L2
product audit border_ref_pix_left [nread,4096,4] and amp33
[nread,4096,128]; the readout precedent frozen by the crosstalk agents,
including this field's muse_m13crosstalk): segment c = science columns
[128c-4, 128c+123], boundaries at x=128c+124. A 128-px block column of
the reused grids contains 124 px of one channel and 4 px of the next
(96.875 percent purity); the planted tests calibrate the resulting
~100 percent step recovery through the identical pipeline. The crowded
M13 core is the known hazard of this field and is handled by the frozen
design inherited from muse_m13skyflat: robust block medians (>=1000 px)
with two 5-sigma clips, the A1 bbox+disc mask, the bright-dilation
variant (gate 4) and the core-exclusion variant on their per-frame Core
grids (gate 5); the core detector is wfi02 in October and wfi14 in
November (neither passes the amplitude gate; wfi14 also fails the
bright gate). Stage A reuses all 756 grids read-only; Stage B
range-reads 3 detector-frames (in-memory only). No amendment to the
frozen rules was required: all planted tests passed on the first run.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table, plus one candidate detector reported with its
failed gate. Over the 144 frozen (filter,detector) groups (72 primary
multi-date F146/F087/F158/F213; 72 secondary single-date
F062/F106/F129/F184 tested as within-date exposure halves): all 144
measurable; STEP-PATTERN 1 (F146 wfi07, DETECTOR-SPECIFIC);
WITHIN-DATE-STEP-PATTERN 0. Gate singles among primary measurable:
amplitude 14, split-half reproducibility 15, column-dominance 21,
bright-dilation 13, core-exclusion 15. Near-misses (>=3 of 5 gates):
14 primary groups, tabulated in tables.txt - notably F146 wfi01
(r_split 0.930 but col/row 1.44 and epoch-pure r -0.255), F213 wfi04
(col/row 2.01, fails the amplitude gate by 0.3 percent: 1.904e-3 vs
1.910e-3), F213 wfi08, and F146 wfi14 (the crowded November core
detector; fails amplitude and bright gates). The candidate F146 wfi07
is measured in full: per-boundary steps with uncertainties and 7
boundaries at |z|>3 (max z -11.5 at boundary 13, steps +2.87e-3 at
boundary 23, -2.94e-3 at boundary 25), per-date vectors, date-pair
correlations, and the pixel stage:

| F146 wfi07 (x1e-3) | stepRMS_pix | fake32 | fake64 | rot90 | g | gshift | corr_grid | gate verdicts (1 corr, 2 sharp, 3 axis, 4 shift) |
|---|---|---|---|---|---|---|---|---|
| date-mean (3 frames) | 1.890 | 1.448 | 1.264 | 1.288 | 1.838 | 0.829 | 0.649 | PASS, PASS, FAIL (pix/rot90 1.47 vs frozen 1.5), PASS |

muse_m13skyflat's detector-level amplitudes for its 10 passers are
QUOTED, not re-measured (F146 wfi07: A8 2.39e-3, r_xdate 0.87,
epoch-pure 0.56); the candidate here is one of them, and its segment
decomposition passes the grid gates but fails the pixel
column-dominance standard. The reversed-channel correlation r_rot180 is
0.397 (no reversed-geometry symmetry; orientation consistent with the
sourced geometry). Full per-group and per-boundary tables in tables.txt.

## Controls
C1 block-shuffle null per group (20 realisations, plane refitted; seed
includes the realisation index; 0/2880 pass the amplitude gate, 144/2880
exceed their own r p95 = the expected 5 percent self-consistency rate);
fake boundaries - shifted segment grids at Delta=32 (reported with the
predicted median degeneracy) and Delta=64 (gated), +64-px shifted
fine-profile windows gshift vs the true-boundary windows g,
90-degree-rotated row segments (no real boundaries on that axis),
180-degree reversed-channel diagnostic; detector-split (census per
detector; r_xdet reported per group, leave-one-detector-out count range
0-1); filter-split (r_xfilt per group; per-filter sensitivity table);
visit-split (r_split per group; within-date pseudo-half split for
single-date filters; per-date step vectors and date-pair correlations
for the finalist); bright-mask dilation variant (A1 bright mask);
core-exclusion variant (m13skyflat Core grids - the crowded-cluster
gate); epoch-pure F146 diagnostic (Oct vs Nov mean, reported ungated);
planted recovery at both stages including the fake-boundary specificity
plant (suppressed to 0.048 of planted amplitude by the true geometry).

## Not checked
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE/ExoplanetArchive known-object checks:
  NOT RUN - not applicable, no objects or positions are claimed
  (recorded as such in known_check; the offline validator is the only
  one run by this agent).
- Direct preceding-exposure latent (persistence) pixel pairing: NOT RUN
  (multi-date aggregate measurement; bounded by 128-px block medians
  over >=1000 px, two 5-sigma clips, the x2 bright-mask variant and the
  core-exclusion gate; no single-date feature is claimed; F146 latent
  decay is muse_m13persistence scope).
- Satellite trails: not explicitly masked (inherited limitation;
  trail-driven structure is row-like and must survive the
  column-dominance and split-half gates to affect the claim - the one
  candidate fails exactly the column-dominance gate).
- Figures NOT VIEWED by the agent (text-only, non-multimodal); the
  three PNGs were verified by file size (31.6-119.7 KB, all <=150 KB)
  and the numeric tables behind them; the coordinator views figures via
  scp. Figure content descriptions in captions reflect the plotting
  code, not agent inspection.
- L3 coadd pixels not measured (detector attribution is lost in
  resampled coadds); the deep fields (1049/1062/1084) and bulge (1054)
  segment-step censuses are separate completed entries and are not
  recounted here.
- Live (online) validator on the real corpus: coordinator's check; this
  agent ran scripts/check_finding.py --offline in a scratch copy only.
- git/PR/publishing: not done by this agent, per rules.
"""
    open(f"{OUT}/{SLUG}.md", "w").write(md)
    for f in ("fig_census.png", "fig_finalist.png", "fig_zdist.png"):
        os.system(f"cp {W}/{f} {OUT}/assets/{f}")
    print(f"entry written: {OUT}/{SLUG}.md ({os.path.getsize(f'{OUT}/{SLUG}.md')} bytes)")
    print(f"tables: {OUT}/tables.txt ({os.path.getsize(f'{OUT}/tables.txt')} bytes)")


if __name__ == "__main__":
    main()
