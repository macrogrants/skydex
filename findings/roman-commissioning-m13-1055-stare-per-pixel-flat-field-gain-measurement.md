---
id: roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement
name: "Roman commissioning: M13 (1055) F146 stare per-pixel flat-field gain measurement"
short_description: "M13 1055 F146 stare per-pixel flat-gain reproducibility per detector vs shift/shuffle nulls"
claim: "Per-pixel flat-field gain residuals are measured in the Roman commissioning M13 stare (program 1055), F146 only, in a sample frozen on 2026-12-14 before any per-pixel statistic: the 12-exposure NONE-dither stare sample built by the M13 sky-flat measurement (4 exposures per date on 2026-10-02, 2026-11-04 and 2026-11-05; roll_ref 239.00 deg in October vs 206.21 deg in November, a 32.8-degree roll change), all 18 detectors, 216 detector-exposures. Per detector-exposure the scalar level and plane are removed from catalogue-masked L2 sky pixels (crowded-core Amendment A1 mask adopted verbatim from the M13 sky-flat search: bbox+1 px for all sources plus 1.0-arcsec discs for AB<19; bright variant bbox+6 px for AB<19 plus 2.0-arcsec discs), planes refitted from the stored sky-flat block grids. The gated observable is the 128-px-block-median HIGH-PASS (pixel-to-pixel, sub-128-px) component of the per-pixel mean maps (epoch A October vs epoch B November pooled), tested by split-half covariance against shift and shuffle nulls, an independence floor, a bright-dilation variant and a core-exclusion sensitivity (blocks within the stored Core grids, 1.5 arcmin of the M13 centre; the centre is on wfi02 in October and wfi14 in November). RESULT: 16 of 18 measurable detectors pass all frozen gates (wfi01 covRMS_hp 5.60e-3 vs max-null floor 0.70e-3, r_epoch 0.017, r_xdet 0.001, r_nov diagnostic 0.104; wfi03 covRMS_hp 6.23e-3 vs max-null floor 0.93e-3, r_epoch 0.022, r_xdet 0.000, r_nov diagnostic 0.059; wfi04 covRMS_hp 5.96e-3 vs max-null floor 0.00e-3, r_epoch 0.022, r_xdet -0.001, r_nov diagnostic 0.060; wfi05 covRMS_hp 6.03e-3 vs max-null floor 0.60e-3, r_epoch 0.023, r_xdet -0.001, r_nov diagnostic 0.064; wfi06 covRMS_hp 6.06e-3 vs max-null floor 0.00e-3, r_epoch 0.021, r_xdet 0.001, r_nov diagnostic 0.136; wfi07 covRMS_hp 5.64e-3 vs max-null floor 0.73e-3, r_epoch 0.023, r_xdet 0.000, r_nov diagnostic 0.051; wfi08 covRMS_hp 6.40e-3 vs max-null floor 0.85e-3, r_epoch 0.028, r_xdet 0.001, r_nov diagnostic 0.061; wfi09 covRMS_hp 6.12e-3 vs max-null floor 1.02e-3, r_epoch 0.025, r_xdet 0.000, r_nov diagnostic 0.062; wfi10 covRMS_hp 7.26e-3 vs max-null floor 1.05e-3, r_epoch 0.032, r_xdet 0.000, r_nov diagnostic 0.115; wfi11 covRMS_hp 6.03e-3 vs max-null floor 0.68e-3, r_epoch 0.020, r_xdet 0.000, r_nov diagnostic 0.157; wfi12 covRMS_hp 5.76e-3 vs max-null floor 0.00e-3, r_epoch 0.021, r_xdet 0.000, r_nov diagnostic 0.081; wfi13 covRMS_hp 5.70e-3 vs max-null floor 0.83e-3, r_epoch 0.019, r_xdet 0.000, r_nov diagnostic 0.156; wfi15 covRMS_hp 6.07e-3 vs max-null floor 0.59e-3, r_epoch 0.021, r_xdet 0.000, r_nov diagnostic 0.184; wfi16 covRMS_hp 6.02e-3 vs max-null floor 0.44e-3, r_epoch 0.025, r_xdet 0.000, r_nov diagnostic 0.067; wfi17 covRMS_hp 5.58e-3 vs max-null floor 0.81e-3, r_epoch 0.021, r_xdet 0.001, r_nov diagnostic 0.158; wfi18 covRMS_hp 7.38e-3 vs max-null floor 0.29e-3, r_epoch 0.034, r_xdet 0.001, r_nov diagnostic 0.185). Median-stack verification passes 16 of 16 gate passers. At least 5 of 18 detectors pass, so the ensemble majority claim applies: a reproducible per-pixel flat is measured in F146 for the M13 stare. Median covRMS_hp is 6.02e-3 against a median max-null floor of 0.70e-3; median r_epoch is 0.022; median within-November same-roll diagnostic r_nov (not gated) is 0.092. Planted white per-pixel pattern (RMS 0.01) recovery and median-stack verification are reported in the summary rows and tables. A passing detector is a CANDIDATE residual per-pixel flat systematic in the L2 cal products only; no astrophysical source is claimed and the sky-pixel estimator does not separate multiplicative gain from additive dark/defect terms, so no physical cause is attributed. Scoped by construction against the M13 large-scale sky-flat measurement (128-px block patterns; scales at and above 128 px are removed here) and against the M13 segment-step, hot-pixel, read-noise, persistence, cosmic-ray, crosstalk and nonlinearity measurements (different observables), and against the wave-39 per-pixel flat siblings in disjoint fields (Kepler tile 1087, bulge 1054, LMC 1018+1006)."
claim_type: measurement
status: candidate
kind: per-pixel-flat-field-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/fig_census.png
    label: "A reproducible amplitude versus null floor. B split-half correlation per detector."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/fig_census.png
  figure_caption: "(A) Per-detector epoch split-half covariance amplitude covRMS_hp (H128 high-pass) against twice the largest shift/shuffle control amplitude; dashed line is the 1e-3 materiality floor; stars mark detectors passing all frozen gates. (B) Cross-epoch correlation r_epoch with the frozen 0.01 pixel-scale gate."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- "Roman WFI 1055 F146 wfi01 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi03 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi04 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi05 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi06 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi07 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi08 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi09 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi10 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi11 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi12 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi13 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi15 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi16 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi17 per-pixel flat residual"
- "Roman WFI 1055 F146 wfi18 per-pixel flat residual"
summary_rows:
- label: "Sample measured"
  value: "18 of 18 detectors measurable (F146); 216 scheduled det-exposures"
  dim: "12 frozen exposures (4 per date x 3 dates, NONE dither), epoch A Oct-02 vs epoch B Nov-04/05 pooled"
- label: "Detectors passing ALL frozen gates"
  value: "16 of 18 measurable"
  dim: "covariance vs max shift/shuffle floor and independence floor, bright dilation, core exclusion (RULES.md)"
- label: "Median reproducible amplitude covRMS_hp"
  value: "6.02 x1e-3 fractional"
  dim: "median max-null amplitude 0.70 x1e-3; materiality floor 1e-3 frozen"
- label: "Median split-half correlation r_epoch"
  value: "0.022"
  dim: "H128 epoch-A vs epoch-B per-pixel maps; frozen gate at least 0.01 at the pixel scale"
- label: "Within-November diagnostic r_nov median"
  value: "0.092"
  dim: "Nov-04 vs Nov-05 same-roll split, descriptive sky-leakage scale, not gated"
- label: "Core-exclusion sensitivity"
  value: "per-detector covRMS_core/covRMS and r_core in tables.txt; gate 4 ratio at least 0.5"
  dim: "stored Core blocks (1.5 arcmin of M13 centre) excluded; bites only on wfi02 (Oct) and wfi14 (Nov)"
- label: "Bright-dilation sensitivity"
  value: "per-detector covRMS_b/covRMS and r_brightcorr in tables.txt; gate 3 ratio at least 0.5 and corr at least 0.5"
  dim: "A1 bright mask (AB<19 bbox+6 px, 2.0-arcsec discs) bounds crowded-core wing leakage"
- label: "Planted recovery"
  value: "corr(D, H128(P)) = 0.9996  RMS ratio = 1.0002  -> PASS"
  dim: "white per-pixel N(0,0.01) pattern into every frame of the target detector; null plant reported in tables.txt"
- label: "Pixel-level verification"
  value: "verified: 16/16 passers"
  dim: "per-pixel median stack (at least 8 of 12 frames), H128, corr at least 0.5 vs mean stack, for gate passers"
- label: "Pilot (crowded-frame determinism)"
  value: "see tables.txt"
  dim: "wfi02 Oct core frame twice identical, plane refit exact, bbox diff-array equals stamp union"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector reproducible per-pixel amplitude covRMS_hp (fractional x1e-3) with max shift/shuffle null floor as error"
  plot:
    mode: points
    x_label: "detector number"
    y_label: "covRMS_hp (fractional x1e-3)"
    series:
    - label: "1055 F146 epoch-A vs epoch-B covRMS_hp"
      color: "#2471a3"
      points:
      - [1, 5.605, 0.697]
      - [2, 4.546, 0.706]
      - [3, 6.230, 0.928]
      - [4, 5.964, 0.000]
      - [5, 6.026, 0.596]
      - [6, 6.062, 0.000]
      - [7, 5.638, 0.732]
      - [8, 6.402, 0.852]
      - [9, 6.115, 1.016]
      - [10, 7.261, 1.054]
      - [11, 6.031, 0.679]
      - [12, 5.761, 0.000]
      - [13, 5.701, 0.826]
      - [14, 4.704, 0.930]
      - [15, 6.075, 0.590]
      - [16, 6.021, 0.437]
      - [17, 5.582, 0.811]
      - [18, 7.384, 0.293]
reproduce:
  command: "sh code/muse_m13flatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/RULES.md
      label: Frozen rules dated 2026-12-14 before any per-pixel statistic
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/run_all.sh
      label: Commands in order (load-gated, 1 worker)
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/run_gated.sh
      label: Load-gated launcher (waits while 1-min load at least 40, never starts at 48 or above, nice 19 ionice 3, thread vars 1)
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied from muse_m13skyflat)
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/flatpix_lib.py
      label: Per-frame fractional maps, Amendment A1 masks, sigma clipping and H128 operator
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/00_pilot.py
      label: Mechanics pilot on wfi02 and wfi18 (determinism, plane identity, bbox union equivalence)
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/01_manifest.py
      label: Frozen 12-exposure F146 sample verification against muse_m13skyflat products
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/02_measure.py
      label: Per-detector epoch stacks, H128 split-half covariance, shift/shuffle nulls, bright and core variants
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/03_analyze.py
      label: Frozen gate verdicts and cross-detector correlations
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/04_planted.py
      label: White per-pixel planted-pattern recovery on the target detector plus null plant
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/05_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh L2 reads
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/06_figs.py
      label: Census, map and gate-sensitivity figures
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/07_make_entry.py
      label: This entry generator
    - path: findings/code/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/tables.txt
      label: Concatenated tables (manifest, pilot, sample, analyze, planted, pixelcheck, verdicts, frame rows)
    - path: findings/assets/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/fig_census.png
      label: Per-detector reproducible amplitude versus null floor and split-half correlation
    - path: findings/assets/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/fig_maps.png
      label: Target-detector epoch-A, epoch-B and full high-pass map centre crops
    - path: findings/assets/roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement/fig_gates.png
      label: Bright and core sensitivity ratios and within-November diagnostic
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 cal ASDF range reads and L4 catalogues in memory; per-frame planes, Core grids and the frozen 12-exposure F146 sample reused read-only from work/muse_m13skyflat (rebuilt by code/muse_m13skyflat/run_all.sh)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement, no objects or positions claimed); novelty checked against the Skydex findings index (1009 findings, no per-pixel flat entry) and the M13 sky-flat, segment-step and hot-pixel entries on 2026-12-14"
reported_to: "not yet"
---

## Evidence
Rules were frozen on 2026-12-14 in RULES.md before any per-pixel statistic
for this search was computed. Method sources read first: the wave-39
per-pixel flat siblings (Kepler tile 1087, bulge 1054, LMC 1018+1006: the
128-px high-pass dedup boundary, the shift/shuffle null set, covariance
gates with an independence floor, bright dilation, planted white patterns
and median-stack verification) and the M13 large-scale sky-flat search
(same stare exposures, 128-px block medians: its Amendment A1 crowded-core
mask, sample, planes and Core grids are reused read-only here). Dedup:
the gated observable is the sub-128-px pixel-to-pixel component only;
the M13 segment-step entry measures 128-column amplifier steps, the
hot-pixel entry counts extreme defective pixels (clipped out here), and
the read-noise entry measures noise scatter -- none is a per-pixel gain
covariance. The pilot (crowded wfi02 October frame) requires identical
repeated frames, an exact plane refit against the sky-flat grids, and an
exact difference-array vs stamp bbox union; details in tables.txt.

## Measured
Sample: the frozen muse_m13skyflat F146 sample (12 exposures, 4 per date;
epoch A 2026-10-02 roll 239.00 deg, epoch B 2026-11-04/05 pooled roll
206.21 deg), 18 detectors. Estimator: Amendment A1 catalogue mask,
per-frame plane from the stored block grids, two 5-sigma clips on the
fractional residual, epoch half-means (valid at 3 of 4 and 6 of 8 frames),
128-px block-median high-pass, split-half covariance. Headline numbers
are in the summary rows; every detector is tabulated in tables.txt
(verdicts) with covRMS_hp, max-null floor, sigma_cov, r_epoch, bright and
core ratios, raw all-scale covariance (descriptive, connects to the
large-scale sky-flat result and gates nothing), r_xdet, r_rot, r_nov and
row/column profile RMS. UNKNOWN-OBJECTS: none -- no object is claimed;
this is an instrument measurement.

REPRODUCIBLE-PER-PIXEL-FLAT detectors (16 of 18 measurable):
- wfi01 covRMS_hp 5.60e-3 vs max-null floor 0.70e-3, r_epoch 0.017, r_xdet 0.001, r_nov diagnostic 0.104 (flags none)
- wfi03 covRMS_hp 6.23e-3 vs max-null floor 0.93e-3, r_epoch 0.022, r_xdet 0.000, r_nov diagnostic 0.059 (flags none)
- wfi04 covRMS_hp 5.96e-3 vs max-null floor 0.00e-3, r_epoch 0.022, r_xdet -0.001, r_nov diagnostic 0.060 (flags none)
- wfi05 covRMS_hp 6.03e-3 vs max-null floor 0.60e-3, r_epoch 0.023, r_xdet -0.001, r_nov diagnostic 0.064 (flags none)
- wfi06 covRMS_hp 6.06e-3 vs max-null floor 0.00e-3, r_epoch 0.021, r_xdet 0.001, r_nov diagnostic 0.136 (flags none)
- wfi07 covRMS_hp 5.64e-3 vs max-null floor 0.73e-3, r_epoch 0.023, r_xdet 0.000, r_nov diagnostic 0.051 (flags none)
- wfi08 covRMS_hp 6.40e-3 vs max-null floor 0.85e-3, r_epoch 0.028, r_xdet 0.001, r_nov diagnostic 0.061 (flags none)
- wfi09 covRMS_hp 6.12e-3 vs max-null floor 1.02e-3, r_epoch 0.025, r_xdet 0.000, r_nov diagnostic 0.062 (flags none)
- wfi10 covRMS_hp 7.26e-3 vs max-null floor 1.05e-3, r_epoch 0.032, r_xdet 0.000, r_nov diagnostic 0.115 (flags none)
- wfi11 covRMS_hp 6.03e-3 vs max-null floor 0.68e-3, r_epoch 0.020, r_xdet 0.000, r_nov diagnostic 0.157 (flags none)
- wfi12 covRMS_hp 5.76e-3 vs max-null floor 0.00e-3, r_epoch 0.021, r_xdet 0.000, r_nov diagnostic 0.081 (flags none)
- wfi13 covRMS_hp 5.70e-3 vs max-null floor 0.83e-3, r_epoch 0.019, r_xdet 0.000, r_nov diagnostic 0.156 (flags none)
- wfi15 covRMS_hp 6.07e-3 vs max-null floor 0.59e-3, r_epoch 0.021, r_xdet 0.000, r_nov diagnostic 0.184 (flags none)
- wfi16 covRMS_hp 6.02e-3 vs max-null floor 0.44e-3, r_epoch 0.025, r_xdet 0.000, r_nov diagnostic 0.067 (flags none)
- wfi17 covRMS_hp 5.58e-3 vs max-null floor 0.81e-3, r_epoch 0.021, r_xdet 0.001, r_nov diagnostic 0.158 (flags none)
- wfi18 covRMS_hp 7.38e-3 vs max-null floor 0.29e-3, r_epoch 0.034, r_xdet 0.001, r_nov diagnostic 0.185 (flags none)

## Controls
Shift (3 circular rolls) and permutation (2) nulls on the epoch-B
high-pass map set the operative amplitude floor per detector; the
independence floor sigma_cov = sqrt(var_A var_B / N) is gated separately.
The bright-dilation variant re-runs the estimator under the stricter A1
bright mask and bounds crowded-core wing leakage (gate 3). Core exclusion
(gate 4) drops every pixel in a stored Core block (within 1.5 arcmin of
the M13 centre in any of the detector's 12 frames). The within-November
split (same roll both dates, r_nov) is reported as a sky-fixed leakage
diagnostic and gates nothing: sky structure repeats there by construction,
so r_nov at or above r_epoch with no cross-epoch signal would indicate
sky leakage rather than a detector flat. Planted recovery (white
0.01-RMS per-pixel pattern in every frame of the target detector,
corr and RMS ratio in tables.txt) and median-stack verification of
passers complete the controls.

## Confidence
Measured quantities are the tabulated covariances, correlations and gate
outcomes. A pass means the same detector pixels sit high/low, fractionally,
in both roll epochs after high-pass filtering, above the shift/shuffle and
independence floors and under both crowded-field sensitivities. It does not
identify the physical cause: the sky-pixel estimator measures
(sky x pixel sensitivity + additive dark/defect terms, plane and block
medians removed), so multiplicative gain and additive structure are not
separated, and that limit accompanies every passing amplitude. Non-passing
detectors are quantified limits at their stated floors (per detector:
twice the max-null amplitude, ten sigma_cov in variance, 1e-3 RMS),
not evidence of a perfect flat.

## Left out
Not checked: a direct preceding-exposure latent (persistence) pixel pairing
(the claimed quantity is a 12-exposure cross-epoch aggregate bounded by
DQ masking, sigma clipping, the bright variant and the cross-roll split;
that observable is measured for F146 by the separate M13 persistence
entry); satellite-trail masking (none applied; single-frame trails dilute
rather than create cross-epoch covariance); filters other than F146 (scope
limit; their large-scale behaviour is the M13 sky-flat entry);
sky-frame rotated stacking (detector-frame repetition across the roll
change is the test); L3 coadds; known-object archive checks (no objects
or positions are claimed). Figures were viewed by the agent after
generation.
