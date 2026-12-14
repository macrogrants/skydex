import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import gain1026_lib as gl

W = "work/muse_1026gain"
SLUG = "roman-1026-f146-readout-segment-level-steps"
EDIR = f"skydex/muse_1026gain/{SLUG}"
os.makedirs(f"{EDIR}/assets", exist_ok=True)
M = pd.read_csv(f"{W}/census.csv").sort_values("det").reset_index(drop=True)
store = np.load(f"{W}/step_store.npz")
P = pd.read_csv(f"{W}/pixel_stage.csv")
pr_grid = pd.read_csv(f"{W}/planted_grid.csv")
pr_pix = pd.read_csv(f"{W}/planted_pixel.csv").iloc[0]
ks = pd.read_csv("work/muse_1026skyflat/maps_summary.csv")
ks12 = ks[ks.det == "wfi12"].iloc[0]
med = lambda c: float(M[c].median())
n_meas = int(M.measurable.sum()); n_cand = int(M.candidate.sum())
gates = (int(M.gate1_amp.sum()), int(M.gate2_rowhalf.sum()), int(M.gate3_coldom.sum()), int(M.gate4_bright.sum()))
# max |SL| boundary
best = (0.0, "", -1)
for det in gl.DET_ORDER:
    SL = store[f"{det}__SL"]
    for c in range(31):
        if np.isfinite(SL[c]) and abs(SL[c]) > best[0]:
            best = (float(SL[c]), det, c)
# pooled z
allz = []
for det in gl.DET_ORDER:
    z = store[f"{det}__SL"] / store[f"{det}__sigma_sh"]
    allz.extend(z[np.isfinite(z)].tolist())
allz = np.array(allz)
n_z3 = int(np.sum(np.abs(allz) > 3)); n_z = len(allz)
bright_fin = int(np.isfinite(M.stepRMS_bright).sum()); bright_r_fin = int(np.isfinite(M.r_rowhalf_bright).sum())
pix = P.iloc[0]
fp = lambda v: f"{v:.3e}"
# ---------------- tables.txt ----------------
tl = []
tl.append("### census.csv (per-detector Stage A, single frame; fractional units)")
tl.append(M.to_csv(index=False))
tl.append("### per-boundary steps: det boundary SL sigma_sh z_sh pseudoSE(half) SL_top SL_bot SL_bright")
for det in gl.DET_ORDER:
    SL = store[f"{det}__SL"]; sg = store[f"{det}__sigma_sh"]; pe = store[f"{det}__pseudoSE"]
    st_ = store[f"{det}__SL_top"]; sb_ = store[f"{det}__SL_bot"]; sbr = store[f"{det}__SL_bright"]
    for c in range(31):
        if np.isfinite(SL[c]):
            tl.append(f"{det} {c} {SL[c]:.4e} {sg[c]:.4e} {SL[c]/sg[c]:+.2f} {pe[c]:.4e} {st_[c]:.4e} {sb_[c]:.4e} {sbr[c]:.4e}")
tl.append("### pixel_stage.csv (Stage B, targeted fallback unless candidates existed)")
tl.append(P.to_csv(index=False))
try:
    ps = np.load(f"{W}/pixel_store.npz")
    tl.append("### pixel per-boundary: det boundary SL_pix SL_grid g gshift SL_fake64 SL_rot90")
    for det in sorted(set(P.det.astype(str))):
        kk = f"1026_F146_{det}"
        for c in range(31):
            tl.append(f"{det} {c} {ps[kk+'__SL_pix'][c]:.4e} {ps[kk+'__SL_grid'][c]:.4e} {ps[kk+'__g'][c]:.4e} "
                      f"{ps[kk+'__gshift'][c]:.4e} {ps[kk+'__SL_fake64'][c]:.4e} {ps[kk+'__SL_rot90'][c]:.4e}")
except Exception as e:
    tl.append(f"pixel store unavailable: {e}")
for fn in ("pilot_report.txt", "census_report.txt", "planted_grid_report.txt", "planted_pixel_report.txt", "pixel_report.txt", "headline_limits.txt", "figs_numbers.txt", "audit_report.txt"):
    tl.append(f"### {fn}")
    tl.append(open(f"{W}/{fn}").read())
open(f"{EDIR}/tables.txt", "w").write("\n".join(tl) + "\n")
for fn in ("fig_census.png", "fig_fallback.png", "fig_zdist.png"):
    import shutil; shutil.copy(f"{W}/{fn}", f"{EDIR}/assets/{fn}")

claim = (
    f"Per-amplifier readout-segment LEVEL STEPS are censused in the single program 1026 exposure of the Roman commissioning "
    f"(filter F146, exposure r0102601001001001001_0001, 101.19905 s, 2026-10-23, all 18 WFI detectors, 18 detector exposures) "
    f"from masked L2 cal pixels, in rules frozen 2026-12-14T15:58Z before any segment statistic. Program 1026 contains exactly "
    f"one exposure in this release (audit of the public-bucket key index: 18 L2 cal keys, one exposure id), so the census is "
    f"CROSS-SECTIONAL within the one frame and epoch/filter reproducibility is NOT FEASIBLE and is never claimed: the frozen "
    f"epoch-split gate of the sibling fields is replaced only by a within-frame top/bottom row-half split, labelled as such. "
    f"The readout segment geometry is SOURCED from on-disk project materials, not assumed: the romancal 1.2.0 refpix module "
    f"vendored in the project (REF 4, CHAN_WIDTH 128, the number of columns in a channel or detector amplifier, N_DETECT_CHAN 32), "
    f"the L2 data-product audit (border_ref_pix_left with 4 columns, amp33 with 128 columns), and the readout-geometry precedent "
    f"frozen in muse_kepgain: each detector is read through 32 segments of 128 raw columns, segment c spanning science columns "
    f"128c-4 to 128c+123, with 31 internal boundaries at x 128c+124. The frozen sample reuses this field's published sky-flat "
    f"grids READ-ONLY (muse_1026skyflat, Amendment A1 bbox mask; 824 to 982 of 1024 blocks kept per detector) after a "
    f"pilot reproducing their published wfi12 A8 and A32 exactly. RESULT: a quantified NULL for within-frame channel-pinned "
    f"segment steps at the frozen sensitivity. 0 of 18 measurable detectors pass all four frozen gates, and no detector passes "
    f"more than one gate (amplitude above twice the block-shuffle floor: 0 detectors; within-frame row-half r at least 0.5 and "
    f"above its shuffle p95: 1, wfi11 at 0.516; column-axis dominance at least 1.5x the row-axis control: 2, wfi02 and wfi09; "
    f"bright-mask dilation consistency: 0). LIMITS: the median segment-scale column-step amplitude is {med('stepRMS_seg')*1e3:.2f} "
    f"x1e-3 fractional against a median shuffle floor of {med('shuffle_med')*1e3:.2f} x1e-3; the per-detector detection floor "
    f"(twice the shuffle median stepRMS) ranges {M.detection_floor_2x.min()*1e3:.2f} to {M.detection_floor_2x.max()*1e3:.2f} x1e-3 "
    f"(median {med('detection_floor_2x')*1e3:.2f}); the median per-boundary shuffle sigma is {med('median_sigma_sh')*1e3:.2f} x1e-3. "
    f"In 3600 block-shuffle realisations (200 per detector, plane refitted) 0 pass the amplitude gate and 0 pass gates 1 to 3 "
    f"jointly; 180 exceed their own row-half p95, the expected 5 percent self-consistency rate of a p95. Pooled per-boundary "
    f"significance is near-Gaussian: |step/sigma_shuffle| above 3 in {n_z3} of {n_z} boundary measurements (1.5 expected if "
    f"Gaussian and the shuffle sigma complete), p99 {np.percentile(np.abs(allz),99):.2f}. A targeted pixel-level measurement of "
    f"wfi12 (the detector with the highest published single-exposure A8 in muse_1026skyflat, quoted {ks12.A8_single_1e3:.2f} x1e-3, "
    f"not re-measured) with exact segment geometry shows its structure is NOT pinned to readout-segment boundaries: "
    f"pixel-grid correlation {pix.gate1_corr_grid:.3f} passes, but sharpness at the true boundaries g/gshift is "
    f"{pix.stepRMS_g/pix.stepRMS_gshift:.2f} (frozen at least 1.5, FAIL) and column dominance pix/rot90 is "
    f"{pix.stepRMS_pix/pix.stepRMS_rot90:.2f} (frozen above 1.5, FAIL), while true-vs-half-channel-shifted pix/fake64 is "
    f"{pix.stepRMS_pix/pix.stepRMS_fake64:.2f} (frozen above 1.10, PASS); r_rot180 {pix.r_rot180:.3f} shows no reversed-geometry "
    f"symmetry. PLANTED recovery passes at both stages (grid: alternating channel pattern corr 1.000 ratio 0.999, single-channel "
    f"pedestal corr 0.999 ratio 1.000, null plant 0.0; pixel differential on wfi12: alternating corr 1.000 ratio 1.000, isolated "
    f"step recovered at 0.910 of planted at the correct boundary 15 with the predicted half-amplitude split under the 64-px "
    f"shifted fake grid (0.414, predicted 0.5), and a pattern pinned to 64-px FAKE boundaries suppressed to 0.049 of its amplitude "
    f"by the true-geometry estimator, frozen at most 0.25). Fake-boundary controls (64-px shifted segment grid gated, 32-px shift "
    f"reported with its predicted median degeneracy, plus-64-px fine-profile windows, 90-degree rotated row segments, 180-degree "
    f"reversed-channel diagnostic, even/odd-row diagnostic) are all computed and reported. The bright-mask variant grids are sparse "
    f"in this field ({bright_fin} of 18 detectors have a finite bright stepRMS and {bright_r_fin} of 18 a finite bright row-half r), "
    f"so gate 4 is correspondingly weak and is stated, not repaired after the results. No astrophysical source or object is claimed "
    f"(UNKNOWN table empty); no cause (bias, reference-pixel correction, flat error) is attributed beyond the named controls; in this "
    f"single pointing a sky-fixed pattern aligned with detector columns cannot be excluded by repetition, and the pixel controls bound "
    f"channel-pinning, not sky origin. This is an instrument-product measurement and its stated sensitivity."
)
short = "Per-amplifier segment steps in the single 1026 F146 exposure: 18-detector census and limits"
assert len(short) <= 120, len(short)

def srow(label, value, dim):
    return f'  - label: "{label}"\n    value: "{value}"\n    dim: "{dim}"'

rows_txt = "\n".join([
    srow("Sample measured", "18 detectors, 18 measurable, 0 candidates",
         "one exposure r0102601001001001001_0001 (F146, 101.19905 s, 2026-10-23) x 18 detectors = 18 detector-exposures, reused read-only from the muse_1026skyflat grids; 1 detector-frame range-read at the pixel stage (targeted fallback wfi12), in-memory only; batch_count omitted because a single exposure is not a batch"),
    srow("Detectors passing ALL frozen gates", "0 of 18 measurable",
         "frozen gates: amplitude above 2x block-shuffle floor; within-frame row-half r at least 0.5 and above shuffle p95; column stepRMS at least 1.5x row-axis control; bright-mask dilation consistency. No detector passes more than one gate; no near-misses at 3 or more gates"),
    srow("Gate singles among measurable", f"amplitude {gates[0]}, row-half {gates[1]}, column-dominance {gates[2]}, bright {gates[3]}",
         "the row-half passer is wfi11 (r_rowhalf 0.516 vs shuffle p95 0.371, amplitude only 1.19x its floor); the column-dominance passers are wfi02 (1.82) and wfi09 (1.55)"),
    srow("Median column-step amplitude", f"{med('stepRMS_seg')*1e3:.3f} x1e-3 fractional (segment-scale post-plane step RMS)",
         f"vs median shuffle floor {med('shuffle_med')*1e3:.3f} x1e-3; median col/row ratio {med('col_row_ratio'):.2f}; median r_rowhalf {med('r_rowhalf'):.3f} vs median shuffle p95 {med('r_rowhalf_sh_p95'):.3f}; median even/odd-row diagnostic r_rowpar {med('r_rowpar'):.3f} (reported, ungated)"),
    srow("Per-detector detection floors", f"2x shuffle median stepRMS {M.detection_floor_2x.min()*1e3:.2f} to {M.detection_floor_2x.max()*1e3:.2f} x1e-3 (median {med('detection_floor_2x')*1e3:.2f})",
         f"median per-boundary shuffle sigma {med('median_sigma_sh')*1e3:.2f} x1e-3; these are the upper limits on any within-frame channel-pinned per-segment step in this field at 128-px channel granularity"),
    srow("Shuffle false positives", "0 of 3600 realisations pass the amplitude gate; 0 pass gates 1-3 jointly",
         "200 block-shuffle realisations per detector, plane refitted; 180 of 3600 exceed their own r_rowhalf p95 (the 5 percent self-consistency rate of a p95)"),
    srow("Pooled per-boundary significance", f"real |z|>3 in {n_z3} of {n_z} vs 1.5 expected",
         f"z = step / shuffle sigma; real |z| p50/p95/p99 {np.percentile(np.abs(allz),50):.2f}/{np.percentile(np.abs(allz),95):.2f}/{np.percentile(np.abs(allz),99):.2f}; largest |step| {best[0]*1e3:.2f} x1e-3 at {best[1]} boundary {best[2]}"),
    srow("Pixel-stage targeted group", "0 of 1 PIXEL-CONFIRMED (fallback = highest published A8_single detector wfi12)",
         f"wfi12: corr_grid {pix.gate1_corr_grid:.3f} PASS, g/gshift {pix.stepRMS_g/pix.stepRMS_gshift:.2f} FAIL, pix/rot90 {pix.stepRMS_pix/pix.stepRMS_rot90:.2f} FAIL, pix/fake64 {pix.stepRMS_pix/pix.stepRMS_fake64:.2f} PASS; r_rot180 {pix.r_rot180:.3f}; r_rowhalf_pix {pix.r_rowhalf_pix:.3f}"),
    srow("muse_1026skyflat comparison (quoted, not re-measured)", f"wfi12 A8_single {ks12.A8_single_1e3:.2f} x1e-3 (highest of 18; median {ks.A8_single_1e3.median():.2f})",
         "their detector-level single-exposure 2D residual amplitudes are quoted context only; the segment decomposition here shows the strongest such detector is not channel-pinned at pixel level"),
    srow("Planted recovery", "ALL PASS (grid + pixel)",
         "grid: alternating corr 1.000 ratio 0.999, pedestal corr 0.999 ratio 1.000, null 0.0; pixel (differential, wfi12): alternating corr 1.000 ratio 1.000, isolated step 0.910 at boundary 15, fake-boundary-pinned plant suppressed to 0.049"),
    srow("Pilot (reuse validation)", "PASS",
         "reproduces muse_1026skyflat published wfi12 A8 12.651031e-3 and A32 19.980244e-3 exactly (diff 0.0) from the same stored grids"),
    srow("Reproducibility gates", "NOT FEASIBLE - stated, never scored",
         "one exposure, one date, one filter: r_split (date/epoch), r_xfilt and the latent predecessor test are NOT DEFINED in program 1026; the within-frame row-half split is the frozen substitute and confers no epoch claim"),
    srow("Bright variant coverage", f"finite bright stepRMS in {bright_fin} of 18; finite bright row-half r in {bright_r_fin} of 18",
         "the muse_1026skyflat bright variant keeps only 337-515 blocks per detector in this crowded field, so half-profile bright correlations are usually undefined; gate 4 is weak here and frozen thresholds were not changed"),
    srow("Segment geometry source", "romancal 1.2.0 refpix (REF=4, CHAN_WIDTH=128, N_DETECT_CHAN=32) + L2 product audit + muse_kepgain frozen geometry",
         "channel c = science columns [128c-4, 128c+123]; 31 internal boundaries at x=128c+124; 180-degree rotation maps channel c to 31-c"),
])

pts1 = "\n".join([f"        - [{i+1}, {r.stepRMS_seg*1e3:.3f}]" for i, r in M.iterrows()])
pts2 = "\n".join([f"        - [{i+1}, {r.detection_floor_2x*1e3:.3f}]" for i, r in M.iterrows()])

code = f"findings/code/{SLUG}"
assets = f"findings/assets/{SLUG}"
def rep(path, label):
    return f'    - path: {path}\n      label: "{label}"'
reps = "\n".join([
    rep(f"{code}/RULES.md", "Frozen rules (dated 2026-12-14T15:58Z, before any segment statistic); single-exposure feasibility verdict and within-frame substitutes stated"),
    rep(f"{code}/run_all.sh", "Commands in order (gated)"),
    rep(f"{code}/run_gated.sh", "Load-gated single-worker launcher (wait at load at least 40, never at least 48, nice 19 ionice 3, thread vars 1)"),
    rep(f"{code}/gain1026_lib.py", "Frozen single-frame Stage-A pipeline library (profiles, cubic segment offsets, steps, within-frame splits, shuffle null) shared by census and planted runs"),
    rep(f"{code}/l3io.py", "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_1026skyflat)"),
    rep(f"{code}/00_audit.py", "Audit-first inventory (bucket key index, frames metadata, grid shapes only; no grid values summarised)"),
    rep(f"{code}/00_pilot.py", "Pilot reproducing muse_1026skyflat published wfi12 A8 and A32 exactly from the same grids (frozen PASS rule)"),
    rep(f"{code}/01_census.py", "Stage A census on the reused muse_1026skyflat grids: both axes, bright variant, within-frame row-half and even/odd splits, cross-detector correlations, C1 shuffle null (200 realisations per detector), frozen gates, leave-one-detector-out"),
    rep(f"{code}/02_planted_grid.py", "Grid-stage planted recovery (alternating, single-pedestal, null) through the identical pipeline"),
    rep(f"{code}/03_pixel.py", "Stage B pixel verification: exact per-channel masked-pixel medians, fine-profile boundary steps g vs shifted gshift, shifted fake grids (32 and 64 px), rot90 row segments, within-frame pixel row halves, rot180 diagnostic, differential plants P1/P2/P3; targeted fallback wfi12"),
    rep(f"{code}/04_summary.py", "Headline limits tables"),
    rep(f"{code}/05_figs.py", "Figure generator (figures viewed by the agent after generation on kurn)"),
    rep(f"{code}/06_make_entry.py", "This entry generator"),
    rep(f"{code}/tables.txt", "Concatenated tables (per-detector census with all gate values, per-boundary steps with shuffle sigma and half-split pseudo-SE for all 18 detectors, pixel-stage gates and per-boundary steps for wfi12, planted grid and pixel reports, pooled z quantiles, shuffle false-positive tally, audit report)"),
    rep(f"{assets}/fig_census.png", "Census overview - amplitude vs shuffle floor with the 2x gate; within-frame row-half r (gated) and even/odd-row r (diagnostic) vs shuffled p95 with the 0.5 gate"),
    rep(f"{assets}/fig_fallback.png", "Targeted fallback wfi12 - pixel vs grid per-boundary steps; boundary steps g vs the plus-64-px shifted (fake) windows gshift"),
    rep(f"{assets}/fig_zdist.png", "Pooled per-boundary significance step/sigma_shuffle, real vs Gaussian reference"),
])

front = f"""---
id: {SLUG}
name: "Roman commissioning: per-amplifier readout-segment level steps in program 1026 (F146) - single-exposure census and limits"
short_description: "{short}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: readout-segment-level-step-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: {assets}/fig_census.png
    label: "A: segment-step amplitude vs block-shuffle floor and the 2x detection floor (18 detectors). B: within-frame row-half correlation (gated) and even/odd-row diagnostic vs shuffled p95 and the 0.5 gate. No detector passes all frozen gates."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: {assets}/fig_census.png
  figure_caption: "(A) Segment-scale column-step amplitude stepRMS_seg vs the block-shuffle floor per detector in the single 1026 F146 exposure; the dotted line is the frozen 2x detection floor. (B) Within-frame top/bottom row-half step correlation (blue, gated at 0.5 and above shuffled p95) and the even/odd-row diagnostic (orange, ungated) against the shuffled p95. No detector passes all four frozen gates, and none passes more than one."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1026 F146 wfi12 readout-segment steps (targeted fallback, highest published A8_single detector)
- Roman WFI 1026 F146 wfi11 segment-step within-frame row-half passer (gate 2 only)
- Roman WFI 1026 F146 wfi02 segment-step column-dominance passer (gate 3 only)
- Roman WFI 1026 F146 {best[1]} boundary {best[2]} largest single segment step in the census
- Roman WFI 1026 F146 per-amplifier segment-step census (18 detectors, single exposure)
summary_rows:
{rows_txt}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026, F146
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector segment-scale column-step amplitude stepRMS (fractional x1e-3) with the 2x block-shuffle detection floor, measured in the single 1026 F146 exposure on the reused muse_1026skyflat grids"
  plot:
    mode: points
    x_label: "detector index (1 = wfi01 ... 18 = wfi18)"
    y_label: "stepRMS_seg and 2x shuffle floor (fractional x1e-3)"
    series:
    - label: "stepRMS_seg (x1e-3)"
      color: "#2471a3"
      points:
{pts1}
    - label: "2x shuffle floor (x1e-3)"
      color: "#a5511b"
      points:
{pts2}
reproduce:
  command: "sh code/muse_1026gain/run_all.sh"
  files:
{reps}
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf and L4 _cat.parquet for program 1026 (range reads, pixel stage only, 1 detector-frame targeted fallback); the muse_1026skyflat entry's stored 128-px block grids (18 detector-exposures of the single 1026 F146 exposure) reused read-only after an exact-reproduction pilot; the grids are rebuilt by that entry's staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the Skydex index (commit 6811e07d), per-program query for 1026 (empty), the findings filenames and the whole project tree 2026-12-14"
reported_to: "not yet"
---
"""

body = """
## Evidence
The observable frozen in RULES.md (2026-12-14T15:58Z, before any segment
statistic) is the per-boundary LEVEL STEP across the 31 internal
readout-channel boundaries of each WFI detector in program 1026 (F146) -
distinct from this field's published whole-detector single-exposure 2D
residual amplitudes (muse_1026skyflat; arcmin maps; quoted here, never
re-measured), the noise covariance of the muse_1026readnoise census
(no amplifier mapping claimed), the muse_1026crosstalk electrical ghost
coefficients (same channel geometry, pair coupling not level offsets),
and the plane and level terms removed before the steps are formed. The
segment geometry is SOURCED on disk (romancal 1.2.0 refpix module:
REF=4, CHAN_WIDTH=128 = the number of columns in a channel (detector
amplifier), N_DETECT_CHAN=32; the L2 product audit border_ref_pix_left
with 4 columns and amp33 with 128 columns; the readout precedent frozen
by muse_kepgain): segment c = science columns [128c-4, 128c+123],
boundaries at x=128c+124. A 128-px block column of the reused grids
contains 124 px of one channel and 4 px of the next (96.875 percent
purity); the planted tests calibrate the resulting step recovery
(observed 99.9 to 100 percent). Program 1026 has exactly one exposure
in this release, so this census is cross-sectional within that frame:
there is no second date, filter or exposure against which a segment
pattern could be shown to reproduce, and no such claim is made. The
frozen substitute is a within-frame top/bottom row-half split (the
even/odd-row split is reported as an interleaved-rows diagnostic only).
Stage A reuses all 18 muse_1026skyflat grids read-only; Stage B
range-reads the single wfi12 frame (in-memory only). No frozen
threshold was widened after any result.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed;
this is an instrument-product measurement whose headline is the verdict
and sensitivity table. Over the 18 detectors: 18 measurable, 0
WITHIN-FRAME-STEP-CANDIDATE (pass all four frozen gates), no
near-misses, and no detector passes more than one gate. Gate singles:
amplitude 0, within-frame row-half 1 (wfi11, r_rowhalf 0.516 vs its
shuffle p95 0.371 but amplitude 1.19x floor), column dominance 2
(wfi02 1.82, wfi09 1.55), bright dilation 0. Median column-step
amplitude 3.87 x1e-3 fractional vs a median shuffle floor of
4.21 x1e-3; median r_rowhalf 0.253 vs median shuffle p95 0.387; median
col/row 1.20. Per-detector detection floors (twice the shuffle median
stepRMS) run 5.77 to 12.56 x1e-3 and the median per-boundary shuffle
sigma is 4.14 x1e-3; those are the upper limits on any within-frame
channel-pinned per-segment step in this field at 128-px channel
granularity. 0 of 3600 shuffle realisations pass the amplitude gate
and 0 pass gates 1 to 3 jointly. Pooled per-boundary significance is
close to Gaussian (above-3 counts 5 of 550 vs 1.5 expected). The
targeted pixel measurement of wfi12 (exact channel geometry, fresh L2
range read) shows its fine-scale structure is NOT segment-pinned:

| wfi12 (stepRMS-like quantities x1e-3) | value | frozen gate | verdict |
|---|---|---|---|
| stepRMS_pix | 5.42 | - | - |
| fake64 shifted grid | 4.75 | true above 1.10x fake64 (1.14x) | PASS |
| rot90 row segments | 4.89 | true above 1.5x rot90 (1.11x) | FAIL (row-axis steps nearly as large - 2D texture) |
| g (boundary +-32 px) | 3.67 | g at least 1.5x gshift (1.27x) | FAIL |
| gshift (+64 px windows) | 2.90 | - | - |
| corr(pixel, grid steps) | 0.833 | at least 0.5 | PASS |
| r_rot180 (reversed channels) | 0.037 | diagnostic | no reversed symmetry |
| r_rowhalf_pix (pixel row halves) | 0.380 | diagnostic | reported |

muse_1026skyflat's detector-level amplitude for wfi12 (A8_single
12.65 x1e-3, the highest of its 18 detectors, quoted not re-measured)
is therefore not organized by readout segment at 128-px channel
granularity. Full per-detector and per-boundary tables are in
tables.txt.

## Controls
C1 block-shuffle null per detector (200 realisations, plane refitted,
seed includes the realisation index; 0 of 3600 pass the amplitude
gate, 180 of 3600 exceed their own r_rowhalf p95 = the expected p95
self-consistency rate, 0 pass gates 1 to 3 jointly); fake boundaries -
shifted segment grids at 32 px (reported with its predicted median
degeneracy) and 64 px (gated), +64-px shifted fine-profile windows,
90-degree rotated row segments, and the 180-degree reversed-channel
diagnostic; detector-split (the census is per detector; r_xdet median
coherence and leave-one-detector-out candidate count 0 to 0);
within-frame splits (top/bottom row halves gated, even/odd rows
reported as a diagnostic with median r 0.700 - interleaved rows share
neighbouring-block texture, which is why the frozen gate uses the
contiguous halves); bright-mask dilation (the Gb variant; sparse in
this field - a finite bright stepRMS in only 11 of 18 detectors and a
finite bright row-half r in 0 of 18, so gate 4 is weak here, stated
plainly); planted recovery at grid and pixel level including
fake-boundary specificity. Epoch, date, filter and visit splits are
NOT FEASIBLE with one exposure and are reported as not defined, never
as passes or nulls.

## Not checked
- Epoch/date/filter reproducibility: NOT FEASIBLE (one exposure, one
  date 2026-10-23, one filter F146). No reproducibility claim is made
  anywhere in this entry.
- Latent-image (predecessor-exposure) test: NOT RUN. Program 1026 has
  no predecessor exposure on any detector in this release, so the test
  cannot be formed inside this program; the measurement is a
  multi-block aggregate (block medians of at least 1000 px, two
  5-sigma clips, bright-dilation variant) and claims no single-date
  sky feature. Cross-program predecessor pairing was not done (1026
  scope only).
- Sky-fixed origin: cannot be excluded by repetition with a single
  pointing. A within-frame candidate aligned with detector columns
  could in principle be sky structure; the pixel fake-boundary and
  rot90 controls bound channel-pinning, not sky origin. No candidate
  survived in any case.
- Satellite trails: not explicitly masked (a trail is row-like and
  would have to survive the column-dominance and row-half gates).
- Known-object catalogues (NED/SIMBAD/Gaia/TNS): NOT RUN - no objects
  or positions are claimed.
- L3 coadd pixels: not measured. The deep-field (1049/1062/1084),
  bulge (1054), Kepler-tile (1087) and M13 (1055) segment-step censuses
  are separate entries and are not recounted here.
- Figures: generated on kurn and VIEWED by the agent (copied to the
  Mac for viewing only, no computation there); all panels legible and
  consistent with the numeric tables in tables.txt.

## Reproduce
sh code/muse_1026gain/run_all.sh (gated; builds the audit, pilot,
census, planted tests, pixel stage, summary, figures and this entry).
"""

# fix bright finite counts quoted in body text from data
body = body.replace("a finite bright stepRMS in only 11 of 18 detectors and a\nfinite bright row-half r in 0 of 18",
                    f"a finite bright stepRMS in only {bright_fin} of 18 detectors and a finite bright row-half r in {bright_r_fin} of 18")
open(f"{EDIR}/{SLUG}.md", "w").write(front + "\n" + body)
print(f"wrote {EDIR}/{SLUG}.md and tables.txt; short_description {len(short)} chars")
print(f"measurable {n_meas} candidates {n_cand} gates {gates} bright_fin {bright_fin}/{bright_r_fin}")
