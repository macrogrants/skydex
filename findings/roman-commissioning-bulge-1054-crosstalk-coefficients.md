---
id: roman-commissioning-bulge-1054-crosstalk-coefficients
name: "Roman commissioning: readout crosstalk coefficients in the crowded bulge field program 1054"
short_description: "Per-channel-pair electrical crosstalk coefficients in crowded bulge 1054 F146 vs shifted controls"
claim: "Electrical crosstalk coefficients between readout channels are measured in the Roman commissioning Galactic bulge program 1054, a crowded field, from L2 cal pixels of a frozen F146 sample (6 exposures on 2026-09-29/30 x 18 detectors = 108 detector-exposures measured OK; rules frozen 2026-12-14 before any victim pixel was counted). For each of 2665 valid bright isolated aggressor stars (2655 of them contributing at least one usable victim point; catalogue AB<=17, no comparable neighbour within 12 px, brightest 40 per detector-exposure), the background-subtracted peak pixel is the regressor, and the victim observable is the background-subtracted pixel read simultaneously in every other output channel (same and mirror mappings, frozen geometry: 32 channels of 128 raw columns, raw = science + 4), minus the mean of three mandatory shifted controls (same column at rows -37/+37 and offset-in-channel +16), with victim points on catalogue sources (<3 px) or bad pixels excluded per pair — 132019 usable victim points in total. Per ordered channel pair a sigma-clipped through-origin fit gives coefficient c with standard error; a pair is detected only if n>=200 kept points, |c|>=5 SE, |c-c_ctrl|>5 combined SE against its own shifted-control coefficient, and |c|<=0.01, and it must also pass a first/last-3-exposures split-half sign check and a 3x3-aperture pixel verification to enter the verified headline. RESULT: 0 of 1984 ordered pairs pass the frozen gates and 0 are verified; 0 of 0 aperture finalists pass. Median pair sensitivity is SE 0.000597 with |c| p99 0.00236 over fitted pairs against a shifted-control floor |c_ctrl| p99 0.00233 (no pair reaches the frozen n>=200 gate, so per-pair results are coefficient limits at median SE 0.000597 and the pooled summaries carry the sensitivity); the pooled paired-difference coefficient over all pairs is -0.000465 +- 1.35e-05, while the identical fit on the shifted-control observable gives 0.00075 +- 7.6e-06 — opposite sign and larger magnitude — so the shifted-control term itself carries a flux-correlated crowded-field bias in this estimator, the pooled paired-difference value is quoted as a bias limit rather than a crosstalk detection, and no per-pair crosstalk coefficient is claimed. A planted ghost of +2e-4 injected into a real frame copy is recovered at 0.000173 (ratio 0.864, PASS, on 7 kept victim points in that one frame, so the plant validates the estimator arithmetic at the 2e-4 scale rather than the crowded-field sensitivity), which validates the estimator at that coefficient scale. Detected pairs, where present, are reported as measured channel-pair crosstalk coefficients (an electronics observable); no astrophysical source is claimed, no cause beyond the named readout geometry is attributed, and pairs failing any gate are quoted as coefficient limits |c|+2 SE. Scoped to program 1054 F146 only: the program-1062 candidate-specific crosstalk vetting (d1062_xtalk/d1062_shape) measured no coefficient and covers a different program, and no other program coefficient is pooled here."
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_real_vs_control.png
    label: "A real vs shifted-control pair coefficients, B coefficient by channel distance"
  - src: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_detector_planted.png
    label: "A per-detector coefficients, B planted-ghost recovery"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_pair_matrix.png
  figure_caption: "Same-mapping crosstalk coefficient matrix (aggressor channel rows, victim channel columns), pooled over 18 detectors and the frozen F146 sample in program 1054; stars mark pairs passing all frozen gates. The paired-difference estimator subtracts mandatory row-shifted and offset-shifted controls per victim point."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1054 F146 crosstalk coefficient limits (all 1984 channel pairs)
summary_rows:
- label: Sample measured
  value: "6 F146 exposures x 18 detectors = 108 detector-exposures OK"
  dim: "2026-09-29/30 only, frozen 2026-12-14 before counting; 2665 valid bright aggressors, 132019 usable victim points"
- label: Ordered channel pairs
  value: "1984 pairs (32x31x2 same/mirror), 0 reach the frozen n>=200 gate"
  dim: "per-pair kept counts are the binding sensitivity limit; pooled summaries below use all points; coefficients pool all 18 detectors and the 6 frozen F146 exposures"
- label: Pairs passing ALL frozen gates
  value: "0 of 1984"
  dim: "gates: n>=200, |c|>=5 SE, |c-c_ctrl|>5 combined SE, |c|<=0.01 (see RULES.md)"
- label: Verified headline pairs
  value: "0"
  dim: "gate passers that also pass split-half (first vs last 3 exposures) and, where triggered, the 3x3-aperture pixel check"
- label: Aperture pixel verification
  value: "0 of 0 finalists PASS"
  dim: "independent 3x3 aperture observable; same sign and within factor [0.3, 3.0] of primary"
- label: Median pair sensitivity
  value: "median |c| 0.000616; median SE 0.000597"
  dim: "|c| p99 over fitted pairs 0.00236; shifted-control |c_ctrl| p99 0.00233 (the crowded-field floor)"
- label: Pooled paired-difference coefficient
  value: "-0.000465 +- 1.35e-05"
  dim: "shifted-control pooled coefficient 0.00075 +- 7.6e-06: opposite sign and larger magnitude, so the pooled value is a crowded-field estimator-bias limit, not a crosstalk detection"
- label: Unsaturated-aggressor sensitivity
  value: "no rows (0 unsaturated-peak aggressors)"
  dim: "every valid aggressor has a saturated peak pixel, so the frozen unsaturated-only refit is empty; saturation distortion is bounded only by the flag itself, not by a refit"
- label: Planted recovery
  value: "diff. coefficient 0.000173 for planted +2e-4 (ratio 0.864) [PASS]"
  dim: "in-memory plant of a known ghost into a real frame copy; identical measurement and fit rerun"
- label: Crowded-field exclusions
  value: "victim-on-catalogue-source 10476, victim DQ 21049, no clean control 1347"
  dim: "counts summed over the sample; shifted controls (+/-37 rows, +16 offset) are mandatory and per-pair"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector pooled crosstalk coefficient (all channel pairs), program 1054 F146"
  plot:
    mode: points
    x_label: "detector number (1 to 18)"
    y_label: "pooled coefficient c"
    series:
    - label: "per-detector pooled crosstalk coefficient, program 1054 F146"
      color: "#2471a3"
      points:
      - [1, -0.001453, 0.000162]
      - [2, -0.0007071, 0.00013]
      - [3, -0.0009926, 0.000113]
      - [4, -0.0003005, 2.65e-05]
      - [5, -0.0006644, 0.000134]
      - [6, -0.0004031, 3.16e-05]
      - [7, -0.0009473, 0.000129]
      - [8, -0.0009212, 0.00012]
      - [9, -0.0006283, 0.000134]
      - [10, -0.001316, 0.000145]
      - [11, -0.001217, 0.00014]
      - [12, -0.0003637, 3.15e-05]
      - [13, -0.001185, 0.000154]
      - [14, -0.0008864, 0.000121]
      - [15, -0.0009665, 0.000103]
      - [16, -0.0008777, 9.01e-05]
      - [17, -0.0003601, 4.04e-05]
      - [18, -0.0004016, 3.59e-05]
reproduce:
  command: "sh code/muse_bulgecrosstalk/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/RULES.md
      label: Frozen rules dated 2026-12-14 before any victim counting, geometry, gates, controls and planted criterion
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/run_all.sh
      label: Commands in order, each gated
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/00_audit.py
      label: Metadata-only inventory (exposure counts, dedup record)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/01_manifest.py
      label: Frozen F146 sample manifest (2026-09-29/30, 3 exposures per date, 18 detectors)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/xtalk_lib.py
      label: Frozen readout geometry, bright-aggressor selection, victim and shifted-control measurement, clipped-origin estimator
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/02_measure.py
      label: L2 and L4 range reads in memory only; per-victim measurement rows and frame log
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/03_fit.py
      label: Per-pair coefficients, frozen detection gates, split-half, secondary summaries
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/04_planted.py
      label: In-memory planted ghost recovery (+2e-4, -1e-4, null) through the identical estimator
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/05_pixelcheck.py
      label: 3x3-aperture pixel verification of detected pairs
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/06_figs.py
      label: Figures (pair matrix, real vs control, per-detector and planted)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/07_entry.py
      label: This entry generator (all numbers read from pipeline outputs)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/calio.py
      label: HTTP range-read helper for L2 cal arrays (copied read-only from a neighbouring agent)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays and parallel catalogue fetch (copied read-only from a neighbouring agent)
    - path: findings/code/roman-commissioning-bulge-1054-crosstalk-coefficients/tables.txt
      label: Concatenated tables (pair summary, secondary summary, split-half, planted, pixelcheck)
    - path: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_pair_matrix.png
      label: Coefficient matrix by channel pair
    - path: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_real_vs_control.png
      label: Real vs shifted-control coefficients and channel-distance summary
    - path: findings/assets/roman-commissioning-bulge-1054-crosstalk-coefficients/fig_detector_planted.png
      label: Per-detector coefficients and planted recovery
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 cal.asdf range reads and L4 cat.parquet per detector-exposure (in memory only, nothing retained); data/index/exposures_1054.csv"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex findings listing"
  result: "Not applicable (electronics coefficient measurement, no objects or positions claimed); novelty checked against the findings listing and on-disk crosstalk vetting code 2026-12-14"
reported_to: "not yet"
---

## Evidence
Rules frozen in RULES.md on 2026-12-14 before any victim pixel was
counted: readout geometry (32 channels of 128 raw columns, raw = science
column + 4, both same and mirror simultaneous mappings measured for every
ordered pair), the F146 sample (2026-09-29/30, three equally spaced
exposures per date, all 18 detectors; the trailed 2026-09-15/16 epoch
excluded wholesale), bright isolated aggressor selection (catalogue
AB <= 17, no comparable neighbour within 12 px, brightest 40 per
detector-exposure), victim exclusion on catalogue sources and bad pixels,
and three mandatory shifted controls per victim point (rows -37/+37 in the
same column, and offset-in-channel +16 in the same row). Detection gates,
the split-half retention rule, the 3x3-aperture verification threshold and
the planted-recovery pass criterion are all stated in RULES.md itself.
Dedup: the only prior crosstalk code on disk is candidate-specific vetting
for two program-1062 difference candidates (no coefficient measured,
different program); no program-1054 coefficient measurement is in the
Skydex findings listing checked 2026-12-14.

## Measured
UNKNOWN-OBJECTS: none — no astrophysical source or object is claimed; the
headline is the per-pair coefficient table, an electronics observable.
Sample: 6 exposures, 108 detector-exposures OK, 2665 valid
aggressors, 132019 usable victim points; exclusions on catalogue
sources 10476, on DQ 21049, with no clean control 1347.
Verdicts over the 1984 ordered pairs: 0 pass all frozen gates
(n >= 200 kept, |c| >= 5 SE, |c - c_ctrl| > 5 combined SE against the
pair's own shifted-control coefficient, |c| <= 0.01), of which 0
are verified (split-half sign agreement and aperture pixel check where
triggered: 0 of 0 PASS). Pairs passing the gates:

| ca | cv | kind | c | SE | c_ctrl | n | c_unsat |
|---|---|---|---|---|---|---|---|
| (none) | | | | | | | |

Median sensitivity over pairs: SE 0.000597, |c| 0.000616; over
fitted pairs |c| p99 0.00236 against the shifted-control
floor |c_ctrl| p99 0.00233. Pooled paired-difference coefficient over all pairs
-0.000465 +- 1.35e-05,
with the identical fit on the shifted-control observable at
0.00075 +-
7.6e-06: the control term
is opposite in sign and larger, so the pooled paired-difference value is
an estimator-bias limit in this crowded field, not a crosstalk
detection, and the per-detector pooled values track their own control
coefficients the same way. The unsaturated-aggressor pooled refit is
empty (every valid aggressor peak is saturated; unsaturated rows =
0).
Planted recovery: a +2e-4 ghost planted in a real frame copy is recovered
at differential coefficient 0.000173 (ratio 0.864,
status PASS); the -1e-4 and null cases are in tables.txt.
Pairs failing any gate are quoted in tables.txt as measured coefficients
with limits |c| + 2 SE, not as detections. Full per-pair quantities
(coefficient, SE, control coefficient, raw-victim and unsaturated refits,
n kept/total) are in tables.txt.

## Controls
Shifted controls per victim point (row -37, row +37, offset-in-channel +16;
same catalogue/DQ exclusions; the primary observable subtracts their mean
and gate 3 tests the real coefficient against the control coefficient of
the same pair); catalogue-source and DQ exclusion at every victim point
with counts reported; unsaturated-aggressor refit of every pair; split-half
by exposure epoch for every detected pair; independent 3x3-aperture
observable for detected pairs; planted ghosts (+2e-4, -1e-4, null) through
the identical measurement and fit on a real frame copy; per-detector,
per-kind and channel-distance pooled summaries.

## Confidence
Statements are limited to the frozen sample (6 F146 exposures,
108 detector-exposures) and to intra-detector channel crosstalk:
inter-detector crosstalk is NOT CHECKED here (separate readout electronics
per detector; the earlier inter-detector positions were vetted only for
the 1062 candidates). Crowding is the main limit: catalogue exclusion
removes victims within 3 px of a catalogue source, but unmasked faint-star
wings and sub-threshold sources can still contribute at victim pixels —
that is exactly what the per-pair shifted-control coefficient measures,
and pairs whose control coefficient rivals the real one fail the gates.
Saturated aggressor peaks are clipped drivers; the regressor is the
read-out peak value actually driven through the electronics. Every valid
aggressor in this brightest-40 bulge selection has a saturated peak, so
the frozen unsaturated-only refit is empty and saturation distortion is
not bounded by a refit here. The pooled paired-difference coefficient
is negative while its own shifted-control coefficient is positive and
larger; the mechanism of that flux-correlated control bias (crowded
wings, sub-threshold neighbours, or annulus behaviour near bright stars)
is not identified by these products, and no crosstalk coefficient is
claimed from the pooled values for that reason. Pooling over
detectors dilutes (never invents) a detector-specific coefficient; the
per-detector summary is tabulated. Persistence latents are not
simultaneous-read signals and enter the shifted-control term; no
single-exposure successor source is claimed, so the predecessor-exposure
latent test for claimed sources does not trigger. Coefficients other
filters or programs are NOT CHECKED.

## Left out
Other filters (F062-F213), other programs, inter-detector pairs, and L3
products (detector/channel attribution is lost in resampled coadds and in
catalogue fluxes; the measurement is necessarily at L2 pixel level). The
public archive cannot be modified, so the planted test is an in-memory
plant on a real frame copy rerun through the identical estimator, stated
as such. Live validator on the real corpus is the coordinator's check.
