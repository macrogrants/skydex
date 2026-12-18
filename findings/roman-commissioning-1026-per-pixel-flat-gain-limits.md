---
id: roman-commissioning-1026-per-pixel-flat-gain-limits
name: "Roman commissioning program 1026 per-pixel flat-gain limits (single-exposure audit)"
short_description: "Single-frame 1026 per-pixel scatter vs err floor (reproducibility unmeasurable, n=1)"
claim: "Program 1026 in the first public Roman commissioning release contains exactly one imaging exposure (audit of the full key listing: 1188 keys under roman/public/1026 in levels L2, L3 and L4; 18 L2 cal.asdf keys = 18 detectors x 1 exposure stem r0102601001001001001_0001, filter F146, exposure time 101.19905 s, start 2026-10-23). The per-pixel flat-gain reproducibility test used in the multi-exposure flatpix siblings (detector-frame stacks split across exposures or epochs, covariance gates on the 8-px high-pass component) requires at least two independent exposures per (filter,detector) group, because a detector-pixel gain must repeat at different pointings to be separated from sky structure and single-exposure noise. With one exposure that test is unmeasurable by construction for every group: the split-half covariance is undefined, and no reproducible per-pixel flat verdict can be issued at any amplitude. This entry is therefore a scoped-stop limits draft with an audit table as its evidence. As a descriptive single-frame cross-sectional measurement only (never a gain measurement), each detector per-pixel fractional scatter after source masking, plane removal and an 8-px high-pass (winsorised RMS) ranges 93.33-104.35 x1e-3 (median 96.95 x1e-3) against the pipeline-error predicted floor median 96.18 x1e-3, over 18 measured detector-exposures; 18 of 18 detectors are measurable-single-frame. The descriptive excess over the err floor, bracketed for a +/-10% err-sigma error, has median bracket [0.00, 12.81, 43.62] x1e-3; that bracket is a sensitivity statement, not a gain detection, because a 10% err-sigma error alone would fake an excess of about 0.44 times the err floor. The model-free per-pixel gain bound is the total scatter itself (median 96.95 x1e-3). The estimator mechanics are validated by a planted 0.01-RMS white per-pixel pattern (PASS (corr 0.995, amplitude ratio 1.01, wfi07; H8 corr 0.987, variance-recovery ratio 1.00)) and an independent pixel estimator (18 of 18 detectors PASS-descriptive at corr at least 0.5, 0 FAIL), but neither creates a second exposure. The smallest reproducible per-pixel gain amplitude testable in program 1026 is unbounded (no test exists until a second exposure is released). No astrophysical source, reproducible flat pattern, measured gain, or physical cause is claimed. Scoped against the large-scale skyflat series (same frame, 128-px blocks), the 1026 segment-step gain census, the 1026 read-noise measurement, and the disjoint-program flatpix siblings; program 1026 only here, with no pooled cross-program statistic."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1026-per-pixel-flat-gain-limits/fig_rms_split.png
    label: "A: total per-pixel scatter vs pipeline-err floor. B: excess bracket for a 10 percent err-sigma error. C: tile breadth."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1026-per-pixel-flat-gain-limits/fig_rms_split.png
  figure_caption: "(A) Descriptive single-frame per-pixel winsorised H8 scatter vs the pipeline-error predicted floor per detector. (B) Excess over the err floor bracketed for a +10 to -10 percent err-sigma error; the bracket is a sensitivity statement, not a gain measurement. (C) Tiles of 16 with scatter variance above the err floor. No panel shows a reproducible gain; program 1026 has one exposure."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 F146 single-exposure per-pixel flat-gain limits
summary_rows:
- label: Exposure inventory (audit)
  value: "1 exposure stem x 18 detectors = 18 L2 cal keys (F146 only)"
  dim: "1188 keys total under roman/public/1026 in keys.tsv (L2, L3, L4); distinct cal stems = 1"
- label: Reproducibility verdict
  value: "0 of 18 groups measurable for reproducibility"
  dim: "sibling split-half covariance gates need at least 2 exposures; n_exp = 1 here"
- label: Measurable-single-frame detectors
  value: "18 of 18 with at least 1e6 H8-valid pixels"
  dim: "18 detector-exposures measured OK; single-frame descriptive only, never a gain verdict"
- label: Median per-pixel scatter A_pix
  value: "96.95 x1e-3 fractional winsorised H8 RMS (range 93.33-104.35 x1e-3)"
  dim: "pipeline-err floor median 96.18 x1e-3; scatter includes photon/read noise"
- label: Excess bracket (model-dependent)
  value: "median [0.00, 12.81, 43.62] x1e-3"
  dim: "for err sigma at +10%, nominal, -10%; a 10% err error alone fakes about 0.44x the err floor"
- label: Model-free gain bound UL_total
  value: "median 96.95 x1e-3 (equals A_pix per detector)"
  dim: "gain variance is at most the total high-pass variance under variance additivity"
- label: Split-half covariance r_split
  value: "n/a - NOT DEFINED"
  dim: "one exposure only; no within-exposure pixel split is substituted (frozen in RULES.md)"
- label: Cross-filter correlation
  value: "n/a - NOT DEFINED"
  dim: "one filter (F146) in the audit"
- label: Planted recovery
  value: "PASS (corr 0.995, amplitude ratio 1.01, wfi07; H8 corr 0.987, variance-recovery ratio 1.00)"
  dim: "white per-pixel pattern RMS exactly 0.01 through the identical single-frame path; mechanics only (frozen)"
- label: Pixel verification (descriptive)
  value: "18 of 18 PASS, 0 FAIL"
  dim: "independent 256-px-plane plus 64-px high-pass estimator on fresh L2 range reads; threshold corr at least 0.5 frozen in RULES.md"
- label: Sensitivity (reproducibility)
  value: "unbounded - no test"
  dim: "smallest testable reproducible per-pixel gain is undefined with one exposure; see claim text"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Program 1026 single-frame median per-pixel H8 scatter A_pix (fractional x1e-3)"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median A_pix (fractional x1e-3)"
    series:
    - label: "program 1026 F146 median A_pix (descriptive)"
      color: "#2471a3"
      points:
      - [1.46, 96.953, 1.930]
reproduce:
  command: "sh code/muse_1026flatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/RULES.md
      label: Frozen rules dated before any per-pixel statistic, with the audit-first Branch A/B decision and the single-frame Branch B design
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/run_all.sh
      label: Commands in order (load gated, one worker)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/run_gated.sh
      label: Load-gated single-worker launcher (refuses at load1 at least 40, never starts at 48 or above)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from the sibling skyflat code)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/flatlib.py
      label: Single-frame fractional-residual library (muse_1026skyflat planes, bbox-primary and disc-bright masks, H8 high-pass)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/00_audit.py
      label: Exposure inventory from keys.tsv, the visit index, one wcs header, the frames_new reuse summary and a read-only Skydex index parse (metadata only)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/01_manifest.py
      label: Frozen sample manifest from the audit (every cal stem, all detectors present, frames_new status check)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/00_pilot.py
      label: Mechanics-only pilot (repeat-read identity, mask equivalence to stamping, plane lookup; no gain statistic)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/01_measure.py
      label: Single-frame per-pixel scatter per detector (H8 winsorised RMS, err floor, excess bracket, bands, bright variant, shuffle/roll controls)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/02_analyze.py
      label: Branch B descriptives (cross-detector correlations, tile breadth, controls summary)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/03_planted.py
      label: Planted 0.01-RMS white per-pixel pattern through the identical single-frame path plus null plant
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/04_pixelcheck.py
      label: Descriptive pixel verification with an independent 256-px-plane and 64-px high-pass estimator on fresh range reads
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/05_figs.py
      label: Figures (scatter vs err floor and excess bracket, stride-4 H8 maps, centre crops and planted differential)
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/06_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-1026-per-pixel-flat-gain-limits/tables.txt
      label: Concatenated tables (audit, index check, manifest, detectors, bands, controls, planted, pixelcheck)
    - path: findings/assets/roman-commissioning-1026-per-pixel-flat-gain-limits/fig_maps.png
      label: Single-frame stride-4 H8 fractional-residual maps for all 18 detectors, shown 4x4-binned for display (descriptive)

    - path: findings/assets/roman-commissioning-1026-per-pixel-flat-gain-limits/fig_rms_split.png
      label: Per-detector total scatter vs pipeline-err floor, excess bracket for a 10 percent err-sigma error, and tile breadth

    - path: findings/assets/roman-commissioning-1026-per-pixel-flat-gain-limits/fig_crops.png
      label: Centre crops of the fractional residual and its H8 high-pass (wfi07), the planted pattern and the planted-minus-real differential
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads (data, dq, dq2, err) and L4 _cat.parquet for the single 1026 exposure; muse_1026skyflat frames_new.csv planes read-only; data/index/keys.tsv and the release visit index for the audit (metadata only)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement limits, no objects or positions claimed); novelty checked against the Skydex index by program and against the skyflat, segment-gain, read-noise and flatpix siblings on disk 2026-12-14"
reported_to: "not yet"
---

## Evidence
The audit-first branch in RULES.md (frozen 2026-12-14T16:43Z on kurn before
any per-pixel statistic) made the outcome mechanical: step 00 tabulates
keys.tsv, the visit index and the reused plane table only, and the branch
is taken from those counts. They show one exposure stem (F146, 18
detectors). No second exposure in program 1026 exists in the release
listing, so the multi-exposure flatpix machinery (detector-frame stacks,
split-half covariance across exposures or epochs, roll-shuffle covariance
gates) has no input. The descriptive single-frame cross-sectional
measurement that follows in this entry was also frozen in RULES.md before
measurement, with the explicit statement that its values cannot upgrade
any verdict. Amendments to RULES.md, if any, are dated there; mechanics-only
fixes to scripts are dated in HANDOFF.md and change no threshold, sample,
or estimator semantic.

## Measured
UNKNOWN-OBJECTS: none - no astrophysical source or object is claimed; the
headline of this entry is the audit table plus the descriptive
single-frame per-pixel scatter table below, labelled
UNMEASURABLE-FOR-REPRODUCIBILITY for every detector. A_pix is the
winsorised RMS (median +/- 5 robust sigma) of the 8-px high-pass
fractional residual (fractional x1e-3); A_err is the white-noise floor
predicted from the pipeline err array, (63/64)*mean(err/plane)^2 under the
same high-pass; the excess bracket [A_ex_lo, A_ex_hi] recomputes the excess
with the err sigma scaled by +10% and -10% respectively. corr-bright is the
correlation between the primary and bright-disc-mask high-pass maps;
r_xdet is the median correlation with the other 17 detectors; tiles is the
count of 16 detector tiles whose winsorised variance exceeds their err
floor. All are descriptive single-frame quantities (no classification is
issued from them, frozen in RULES.md).

| filt | det | H-valid px | A_pix | A_err | excess bracket | A_ex | corr-bright | r_xdet | tiles/16 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| F146 | wfi01 | 12497769 | 104.35 | 102.52 | 0.00..48.74 | 19.46 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi02 | 11393938 | 96.99 | 96.35 | 0.00..43.44 | 11.08 | 1.00 | 0.00 | 15 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi03 | 12913028 | 101.17 | 99.96 | 0.00..46.28 | 15.60 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi04 | 13166233 | 100.20 | 99.55 | 0.00..44.85 | 11.33 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi05 | 12740966 | 96.26 | 95.47 | 0.00..43.41 | 12.37 | 1.00 | 0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi06 | 12817893 | 100.02 | 98.75 | 0.00..45.89 | 15.90 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi07 | 12396362 | 95.41 | 94.67 | 0.00..42.93 | 11.85 | 1.00 | 0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi08 | 12233070 | 95.98 | 95.11 | 0.00..43.41 | 12.88 | 1.00 | 0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi09 | 12181376 | 96.67 | 95.93 | 0.00..43.47 | 11.86 | 1.00 | 0.00 | 15 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi10 | 13048225 | 98.23 | 97.90 | 0.00..43.44 | 8.13 | 1.00 | -0.00 | 14 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi11 | 12978471 | 96.92 | 95.89 | 0.00..44.10 | 14.06 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi12 | 12929542 | 97.83 | 96.68 | 0.00..44.70 | 14.91 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi13 | 12953113 | 100.34 | 99.32 | 0.00..45.59 | 14.30 | 1.00 | 0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi14 | 12873342 | 96.08 | 95.58 | 0.00..42.80 | 9.79 | 1.00 | -0.00 | 15 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi15 | 13302913 | 99.71 | 98.56 | 0.00..45.53 | 15.09 | 1.00 | 0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi16 | 13236161 | 96.86 | 96.01 | 0.00..43.75 | 12.75 | 1.00 | -0.00 | 15 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi17 | 12028768 | 93.33 | 92.56 | 0.00..42.08 | 11.95 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |
| F146 | wfi18 | 12895625 | 95.63 | 94.63 | 0.00..43.49 | 13.76 | 1.00 | -0.00 | 16 | UNMEASURABLE-FOR-REPRODUCIBILITY |

Sensitivity statement (frozen wording template with measured numbers):
the reproducibility test requires at least 2 exposures; program 1026 has
exactly 1 exposure (101.19905 s, F146, 2026-10-23), so the smallest
reproducible per-pixel gain amplitude this program can test is unbounded
(no test). Within the single frame, the model-free per-pixel gain bound is
the total winsorised H8 scatter A_pix per detector (median 96.95 x1e-3,
dominated by photon and read noise); under the stated assumption that the
pipeline err sigma is accurate to +/-10%, the excess bracket median is
[0.00, 43.62] x1e-3, and a 10% err-sigma error alone
would fake an excess of about 0.44 times the err floor (median
96.18 x1e-3) — the bracket is a sensitivity statement, not a gain
measurement. A single-snapshot scatter pattern, whatever its amplitude
against the err floor, is inseparable between per-pixel gain, photon/read
noise model error, faint-source wings below the mask and latent images
from exposures in other programs on the same detectors, and is therefore
reported without attribution.

## Controls
Err-shuffle (20 permutations of the err map per detector; degenerate by
construction because mean(err^2) is permutation-invariant, reported as a
mechanics check); pixel permutation (the RMS is unchanged by construction,
reported to show no shuffle can manufacture scatter in one frame); roll
correlations of the high-pass map (spatial-correlation descriptive);
bright-disc-mask variant (normal-radius discs for mag below 19, same
plane; mask-leakage indicator only); cross-detector and 180-degree rotation
descriptive correlations; planted white per-pixel pattern of RMS exactly
0.01 through the identical single-frame path (PASS (corr 0.995, amplitude ratio 1.01, wfi07; H8 corr 0.987, variance-recovery ratio 1.00)); independent
pixel-level estimator (256-px-block plane, three-pass 4-sigma clip, 64-px
high-pass, fresh range reads; 18 of 18 detectors
PASS-descriptive at the frozen corr threshold 0.5, 0 FAIL -
descriptive verification only). Not computed because undefined with one
exposure: split-half covariance/correlation, cross-filter correlations,
and every multi-exposure flatpix gate. Latent/persistence pairing against
a preceding exposure is NOT CHECKED and NOT APPLICABLE inside program 1026
(single exposure; stated with that reason, never recorded as a pass);
latents from other programs on the same detectors remain a stated limit
on the descriptive scatter.

## Confidence
Statements are limited to the audited release listing and the single
101-second F146 exposure it contains. The plane, masking rule and 8-px
high-pass follow the sibling flatpix estimators, and the planted and pixel
checks validate the single-frame mechanics; they do not validate
reproducibility, which is untestable here, and they do not validate the
pipeline err array as a noise model beyond the stated +/-10% bracket.
Satellite trails are not explicitly masked (a stated limit inherited from
the neighbouring entries); in one snapshot a trail contributes to the
descriptive scatter with no split gate to reject it.

## Left out
L3 coadds are not measured (detector attribution is lost in resampled
coadds, and with one exposure there is no cross-exposure term to save).
Exposures of other programs are not pooled as a substitute second epoch
(1026-only scope, frozen): a cross-program detector-frame comparison
would belong to the other programs' entries, not this one. Live validator
on the real corpus is the coordinator's check. No objects and no
candidates are claimed outside the audit and descriptive tables.
