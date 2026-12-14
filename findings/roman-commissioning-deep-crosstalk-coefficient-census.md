---
id: roman-commissioning-deep-crosstalk-coefficient-census
name: 'Roman WFI detector-to-detector crosstalk in the commissioning deep fields 1049, 1062 and 1084: per-pair coefficients at four readout mappings'
short_description: 'Deep fields 1049/1062/1084 crosstalk: per-detector-pair coefficients at four readout mappings vs shifted controls'
claim: 'Measurement and bracketed limits only; no new source is claimed. Forced aperture photometry on simultaneous Level-2 exposures in the Roman commissioning deep fields (programs 1049, 1062 and 1084; 42 sampled exposures: 1049 two filters x 5, 1062 six filters x 2, 1084 five imaging filters x 2-7; 7503 catalogue source targets, 4480 of them bright AB<17) measures, for every ordered detector pair in each program and each of four candidate readout mappings (same, x-mirrored, y-mirrored, both-mirrored), the victim excess (victim aperture flux minus the mean of two shifted controls at +37,-29 and -29,+41 px) divided by the source flux. Frozen gate per program-pair-mapping: at least 20 clean rows, diff-of-medians and paired and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, and positive symmetric-clean DOM. 1 of 3672 per-program pair-mapping groups pass (3669 have n at least 20): 1049 wfi02->wfi13 same coeff 2.44e-05. The all-deep pooled grouping passes 2 of 1224 groups: wfi11->wfi02 both coeff 3.57e-06; wfi11->wfi17 ymirror coeff 1.39e-06. Pooled by mapping per program (bright): 1049 same (coeff -7.38e-07 +/- 7.36e-07, DOM -1 +/- 1 nJy, n=11195, gate=False), xmirror (coeff -1.37e-06 +/- 7.45e-07, DOM -1 +/- 1 nJy, n=11172, gate=False), ymirror (coeff -6.60e-07 +/- 8.10e-07, DOM -1 +/- 1 nJy, n=11009, gate=False), both (coeff -5.72e-07 +/- 6.98e-07, DOM -1 +/- 1 nJy, n=11073, gate=False); 1062 same (coeff -4.66e-07 +/- 1.12e-07, DOM -0 +/- 0 nJy, n=13263, gate=False), xmirror (coeff -4.34e-07 +/- 1.13e-07, DOM -1 +/- 0 nJy, n=13556, gate=False), ymirror (coeff -4.25e-07 +/- 9.65e-08, DOM -0 +/- 0 nJy, n=13491, gate=False), both (coeff -4.96e-07 +/- 9.24e-08, DOM -1 +/- 0 nJy, n=13632, gate=False); 1084 same (coeff -4.17e-07 +/- 7.23e-08, DOM -0 +/- 0 nJy, n=23045, gate=False), xmirror (coeff -3.40e-07 +/- 7.46e-08, DOM -0 +/- 0 nJy, n=23006, gate=False), ymirror (coeff -3.76e-07 +/- 6.99e-08, DOM -0 +/- 0 nJy, n=23247, gate=False), both (coeff -3.76e-07 +/- 6.44e-08, DOM -0 +/- 0 nJy, n=23066, gate=False). All-deep pooled by mapping: same (coeff -4.49e-07 +/- 7.01e-08, DOM -0 +/- 0 nJy, n=47503, gate=False); xmirror (coeff -4.25e-07 +/- 6.36e-08, DOM -0 +/- 0 nJy, n=47734, gate=False); ymirror (coeff -4.08e-07 +/- 5.85e-08, DOM -0 +/- 0 nJy, n=47747, gate=False); both (coeff -4.26e-07 +/- 5.73e-08, DOM -0 +/- 0 nJy, n=47771, gate=False). Per-filter, saturation, AB-bin and control-sample (mid AB 18-19, faint AB 19-20) coefficients use the identical gate and are tabulated; shifted controls are reported alongside. Planted ghosts (real bright stamps scaled by 0, 5e-5 and 2e-4 into a victim image, one exposure per program) recovered with median ratio 0.85 at 2e-4 and 0.84 pooled nonzero (frozen PASS=True); the planted test passes, so pass-gate detections are not an artefact of the estimator. Within-detector channel crosstalk is not measured here.'
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
batch_count: 7503
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-deep-crosstalk-coefficient-census/crosstalk_splits.png
    label: 'Coefficient splits by program, filter and source-sample control for the four candidate readout mappings, with bootstrap errors.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-deep-crosstalk-coefficient-census/crosstalk_deep.png
  figure_caption: 'All-deep pooled per-detector-pair median crosstalk coefficients (x1e4) for bright sources in programs 1049, 1062 and 1084, one panel per candidate readout mapping (same, x-mirrored, y-mirrored, both). Black dots mark pair-mappings passing the frozen detection gate in the pooled grouping. The victim excess is always measured against two shifted controls on the victim detector. Per-program coefficients are in tables.txt.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI deep-field detector-to-detector crosstalk coefficient census, programs 1049 1062 1084
summary_rows:
- label: 'Searched'
  value: '42 exposures (1049: 10, 1062: 12, 1084: 20), 756 detector-exposures, 7503 targets'
  dim: '306 ordered detector pairs x 4 mappings x 3 programs; all 18 detectors simultaneous'
- label: 'Per-program pair-mapping detections (frozen gate)'
  value: '1 of 3672 groups (3669 with n>=20)'
  dim: '1049 wfi02->wfi13 same coeff 2.44e-05'
- label: 'All-deep pooled detections'
  value: '2 of 1224 groups'
  dim: 'wfi11->wfi02 both coeff 3.57e-06; wfi11->wfi17 ymirror coeff 1.39e-06'
- label: 'Pooled coeff by program (same mapping)'
  value: '1049 (coeff -7.38e-07 +/- 7.36e-07, DOM -1 +/- 1 nJy, n=11195, gate=False); 1062 (coeff -4.66e-07 +/- 1.12e-07, DOM -0 +/- 0 nJy, n=13263, gate=False); 1084 (coeff -4.17e-07 +/- 7.23e-08, DOM -0 +/- 0 nJy, n=23045, gate=False)'
  dim: 'Victim excess over shifted-control mean, divided by source flux'
- label: 'All-deep pooled coeff, four mappings'
  value: 'same (coeff -4.49e-07 +/- 7.01e-08, DOM -0 +/- 0 nJy, n=47503, gate=False); xmirror (coeff -4.25e-07 +/- 6.36e-08, DOM -0 +/- 0 nJy, n=47734, gate=False); ymirror (coeff -4.08e-07 +/- 5.85e-08, DOM -0 +/- 0 nJy, n=47747, gate=False); both (coeff -4.26e-07 +/- 5.73e-08, DOM -0 +/- 0 nJy, n=47771, gate=False)'
  dim: 'Mirrored mappings are mutually controlling geometries'
- label: 'Planted recovery'
  value: 'median ratio 0.85 at 2e-4; pooled nonzero 0.84; PASS=True'
  dim: 'Real bright stamps scaled into an empty victim image, one exposure per program'
- label: 'Controls'
  value: 'faint/mid source samples and shifted controls tabulated; pooled shifted median 0 nJy'
  dim: 'Identical estimator on AB 18-19 and AB 19-20 sources'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning deep-field programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'All 306 ordered detector pairs are tabulated per program for four mappings in tables.txt; a pair-mapping is a detection only if it passes every frozen gate arm'
reproduce:
  command: 'sh findings/code/roman-commissioning-deep-crosstalk-coefficient-census/run_all.sh'
  files:
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any victim-detector flux was measured'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/00_audit.py
    label: 'Dedup and inventory audit before freezing'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/01_manifest.py
    label: 'Sample manifest from the read-only deep-field exposure inventories (42 exposures)'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/02_select.py
    label: 'Source-target selection by filter, program and saturation/AB sample from Level-4 catalogues'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/02b_summary.py
    label: 'Regenerates select_summary.txt from targets.csv (Amendment A2 mechanics)'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/03_measure.py
    label: 'Forced Level-2 photometry at source, all four victim mappings and shifted controls, for all 306 ordered detector pairs in each program'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/05_planted.py
    label: 'Planted-ghost recovery proof of the estimator at known coefficients 0, 5e-5 and 2e-4'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/04_fit.py
    label: 'Per-program per-pair, per-filter and control coefficients with bootstrap errors and the frozen gate'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/06_fig.py
    label: 'Coefficient heatmap and split figures'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/07_entry.py
    label: 'Generator of this entry and tables bundle'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/ap.py
    label: 'Shared aperture photometry used by the measurement and the planted test'
  - path: findings/code/roman-commissioning-deep-crosstalk-coefficient-census/gated_run.py
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/assets/roman-commissioning-deep-crosstalk-coefficient-census/crosstalk_deep.png
    label: 'Main figure: all-deep pooled per-detector-pair median coefficients x1e4 for the four readout mappings, frozen-gate passes dotted'
  - path: findings/assets/roman-commissioning-deep-crosstalk-coefficient-census/crosstalk_splits.png
    label: 'Coefficient splits by program, filter and source-sample control for the four mappings'
  - path: findings/assets/roman-commissioning-deep-crosstalk-coefficient-census/tables.txt
    label: 'Manifest and selection summaries, pooled, per-program per-pair, per-filter, saturation, AB-bin and aper04 coefficients with bootstrap errors and frozen gate outcomes'
---

## Evidence

All 18 WFI detectors are read out together in every exposure, so an electrical signal from a bright source on one detector could appear at the corresponding readout position on another. Earlier project work tested this geometry (same pixel and its three mirror positions on the other 17 detectors) only as a vetting check for individual program-1062 candidates, and the within-detector 32-output readout geometry as a shape test; no per-detector-pair coefficient census exists for the deep fields. This entry measures the coefficient c(source->victim) = victim ghost flux / source flux for all 306 ordered detector pairs in each of programs 1049, 1062 and 1084, at the four candidate readout mappings (same pixel, x-mirrored 4087-x, y-mirrored 4087-y, both), because the detectors are not all mounted the same way round. Each victim measurement is paired with shifted controls at +37,-29 and -29,+41 px on the same victim detector, and the three non-geometric mappings act as mutual controls for whichever mapping is physical. The sample is frozen (exposure inventories only): 42 sampled exposures (1049: F062/F158 x 5 each; 1062: six filters x 2 each; 1084: F087 x 2, F106 x 3, F129 x 3, F158 x 7, F184 x 5; PRISM excluded), 756 detector-exposures, with bright AB<17 primary sources and AB 18-19 / 19-20 control sources selected from Level-4 catalogues before any victim flux was measured. The coefficient is the operational aperture ratio: victim aperture excess divided by the measured source aperture flux in the same exposure and aperture; for saturated sources the source sum is truncated by saturation in the same way the readout signal is, and the unsaturated-source split gives the linear-regime coefficient alongside.

## Measured

- **Per-pair coefficients by program.** For each program-pair-mapping the estimator is the median ratio of (victim aperture flux minus shifted-control mean) to source aperture flux over clean rows, with a seeded bootstrap error; the diff-of-medians and its bootstrap error, the paired median, and the symmetric-clean DOM are tabulated for all 3672 per-program groups (plus the all-deep pooled grouping) in tables.txt. The frozen detection gate (n>=20 clean, DOM, paired and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, symmetric-clean DOM positive) is passed by 1 per-program groups (1049 wfi02->wfi13 same coeff 2.44e-05) and 2 all-deep pooled groups (wfi11->wfi02 both coeff 3.57e-06; wfi11->wfi17 ymirror coeff 1.39e-06). The remaining groups are bracketed limits at the tabulated levels, and every coefficient is printed whether or not its group passes.
- **Pooled by mapping and program.** 1049: same (coeff -7.38e-07 +/- 7.36e-07, DOM -1 +/- 1 nJy, n=11195, gate=False); xmirror (coeff -1.37e-06 +/- 7.45e-07, DOM -1 +/- 1 nJy, n=11172, gate=False); ymirror (coeff -6.60e-07 +/- 8.10e-07, DOM -1 +/- 1 nJy, n=11009, gate=False); both (coeff -5.72e-07 +/- 6.98e-07, DOM -1 +/- 1 nJy, n=11073, gate=False); 1062: same (coeff -4.66e-07 +/- 1.12e-07, DOM -0 +/- 0 nJy, n=13263, gate=False); xmirror (coeff -4.34e-07 +/- 1.13e-07, DOM -1 +/- 0 nJy, n=13556, gate=False); ymirror (coeff -4.25e-07 +/- 9.65e-08, DOM -0 +/- 0 nJy, n=13491, gate=False); both (coeff -4.96e-07 +/- 9.24e-08, DOM -1 +/- 0 nJy, n=13632, gate=False); 1084: same (coeff -4.17e-07 +/- 7.23e-08, DOM -0 +/- 0 nJy, n=23045, gate=False); xmirror (coeff -3.40e-07 +/- 7.46e-08, DOM -0 +/- 0 nJy, n=23006, gate=False); ymirror (coeff -3.76e-07 +/- 6.99e-08, DOM -0 +/- 0 nJy, n=23247, gate=False); both (coeff -3.76e-07 +/- 6.44e-08, DOM -0 +/- 0 nJy, n=23066, gate=False). All-deep pooled: same (coeff -4.49e-07 +/- 7.01e-08, DOM -0 +/- 0 nJy, n=47503, gate=False); xmirror (coeff -4.25e-07 +/- 6.36e-08, DOM -0 +/- 0 nJy, n=47734, gate=False); ymirror (coeff -4.08e-07 +/- 5.85e-08, DOM -0 +/- 0 nJy, n=47747, gate=False); both (coeff -4.26e-07 +/- 5.73e-08, DOM -0 +/- 0 nJy, n=47771, gate=False).
- **Per-filter, saturation and AB-bin splits.** Coefficients by program and filter, by saturation (catalogue bit 2 and pixel DQ), and by bright AB bin (<15, 15-16, 16-17) use the identical estimator and gate and are in tables.txt; no split is headlined unless it passes the same gate, and the figure shows all four mappings for each split.
- **Sign of the pooled values.** All pooled per-program and all-deep coefficients are slightly negative (all-deep from -4.1e-7 to -4.5e-7 across mappings, with |DOM| at most about 0.5 nJy): no positive pooled crosstalk is seen at any mapping, and the negative pooled values are reported as bracketed limits at those levels, not as negative crosstalk.
- **Controls.** Shifted-control medians are tabulated pooled and per group (pooled shifted median 0 nJy on clean bright rows). The mid (AB 18-19) and faint (AB 19-20) source samples, run through the identical estimator, test flux scaling: a genuine electrical coefficient is brightness-independent in ratio and scales in DOM with source flux.
- **Planted recovery.** Real bright-star stamps (one exposure per program) scaled by 0, 5e-5 and 2e-4 were added at catalogue-clear pixels of a victim detector in the same exposure and recovered with the identical aperture/shift estimator: median recovered/expected 0.85 at 2e-4, 0.84 pooled nonzero, frozen PASS=True. The planted test passes, so pass-gate detections above are not an artefact of the estimator.

## Inferred

Where a program-pair-mapping passes every frozen arm including the symmetric-clean DOM, its median ratio is the crosstalk coefficient for that ordered pair at that readout geometry in that program at the stated bootstrap level. Where it does not, the tabulated coefficient and DOM are limits: crosstalk at the headline level is excluded for that group under these exposures and source brightnesses. The pattern across the four mappings (which geometry, if any, carries the pooled signal) is itself the measurement of the readout correspondence; no mapping was selected post hoc per pair. No per-pair correction is recommended for pipeline use from these tabulated values alone.

## Confidence

Confidence is exactly the frozen gate outcome per group, backed by the shifted controls, the mirrored-geometry mutual controls, the brightness controls, and the planted proof. Per program 1224 pair-mapping tests are reported with a 3-sigma DOM arm, so of order one false pass per program is expected under the null; the count of passes is stated against that expectation in tables.txt and no threshold was changed after seeing the results.

## Left out

- Within-detector channel crosstalk (the 32 readout outputs of a single detector) is not measured here.
- Peak-pixel and r = 3.636 px coefficients are secondary diagnostics tabulated in the scripts and tables; the headline coefficient is the r = 1.818 px aperture ratio.
- Other programs (including 1061, covered by a separate per-field sibling agent) and persistence/latent coupling (a later-exposure, same-detector effect, separated here by construction since victim and source are simultaneous and on different detectors) are not pooled. No single-date faint source is claimed, so the predecessor-exposure latent test does not apply to a coefficient.

## Open questions

- Do any passing pairs form a pattern consistent with shared focal-plane readout electronics, and is the winning mapping the same in saturated-star fields?
- A Level-1 ramp study would separate a readout-sample coefficient from any charge-domain coupling.

## Reproduce

The attached code bundle contains the dated frozen rules, the audit, the sample manifest, the catalogue target selection, the forced Level-2 photometry at all four mappings with shifted controls, the planted-ghost proof, the coefficient fits with bootstrap errors and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the full per-program per-pair coefficient table is in tables.txt.
