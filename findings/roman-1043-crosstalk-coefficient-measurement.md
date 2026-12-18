---
id: roman-1043-crosstalk-coefficient-measurement
name: 'Roman WFI detector-to-detector crosstalk coefficients in program 1043: three epochs, mirrored versus same readout geometry'
short_description: 'Program 1043 crosstalk coefficients for 306 detector pairs in three epochs, mirrored vs same geometry'
claim: 'Measurement and bracketed limits only; no new source is claimed. Forced Level-2 aperture photometry was measured for every bright, mid and faint catalogue target on its source detector and, in the same exposure, at the four candidate readout positions (same, x-mirrored, y-mirrored, both-mirrored) on every other detector, with two shifted-pixel controls per position, for 12 program-1043 main-pointing exposures (F062 and F158, 66.41 s, two exposures in each of the three epochs E1-E3, 2026-09-20 to 2026-12-06; 216 detector-exposures; 2159 targets in total and 88060 bright target-victim-mapping rows). Per ordered detector pair (306 pairs) and mapping (1224 tests) the primary excess is the victim aperture flux minus the mean of the two shifted controls, and the coefficient is its median ratio to the source flux, with bootstrap errors. A pooled coefficient is headlined only under the frozen pooling rule: all three epoch diff-of-medians positive, none below -2 times its bootstrap error, and an epoch-coefficient heterogeneity chi-square with p above 0.01; 129 of 1224 pooled groups pass the pooling rule. 1 pooled (pair, mapping) group(s) pass the full frozen detection gate (n at least 20 clean rows, diff-of-medians and paired-difference medians positive, diff-of-medians over three times its bootstrap error, coefficient over twice its bootstrap error, symmetric-clean diff-of-medians positive, plus the pooling rule) and 0 per-epoch groups pass the same gate at n at least 12 within an epoch; every other group is a bracketed limit. The pooled group(s) passing are: wfi18 -> wfi08 (same mapping, n=63, DOM 23.0 +/- 6.7 nJy, coeff 3.751e-05 +/- 1.427e-05). One passing group in 1224 tests is within the expected false-positive count (below about 2 from the 3-sigma diff-of-medians arm alone, stated in the frozen rules), so this pair is reported as a marginal gate-passing bracket, not as an established correction. Pooled-by-mapping bright results (all pairs combined, descriptive): same: DOM -1.7 +/- 0.6 nJy, coeff -2.275e-06 +/- 4.576e-07 (n=16433); xmirror: DOM -1.4 +/- 0.5 nJy, coeff -2.391e-06 +/- 5.384e-07 (n=16385); ymirror: DOM -0.8 +/- 0.6 nJy, coeff -1.752e-06 +/- 5.175e-07 (n=16400); both: DOM -1.5 +/- 0.5 nJy, coeff -2.037e-06 +/- 4.726e-07 (n=16418). Planted recovery passes the frozen criteria (real bright-star stamps scaled by 0, 5e-5 and 2e-4 added to empty pixels of a victim image in the same exposure and recovered with the identical estimator); detection language is used only where the frozen gate passes. Mirrored and same mappings, shifted-pixel controls, the mid and faint brightness controls, the saturation split, per-epoch stability and per-pair coefficients are tabulated in full; no detector-pair correction is recommended unless it passes the frozen gate in at least two epochs.'
claim_type: measurement
status: candidate
kind: program-1043-crosstalk-coefficient-measurement
batch_count: 2159
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1043-crosstalk-coefficient-measurement/crosstalk_1043_controls.png
    label: 'Planted recovery (left, coefficients 0, 5e-5 and 2e-4) and control diff-of-medians by mapping for mid (AB 17-18), faint (AB 19-20) and bright saturation splits (right).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-crosstalk-coefficient-measurement/crosstalk_1043.png
  figure_caption: 'Top left: bright diff-of-medians by readout mapping, pooled (black) and per epoch E1-E3. Top right: bright median coefficients by mapping. Bottom left: per-pair pooled coefficient distributions for the 306 pairs per mapping. Bottom right: per-pair coefficients in E1 against E2 and E3 (99th-percentile clipped), the epoch-stability diagnostic behind the frozen pooling rule.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043
summary_rows:
- label: 'Searched'
  value: '12 exposures x 18 detectors in 3 epochs (F062/F158); 2159 source targets; 306 ordered pairs x 4 mappings'
  dim: 'Program 1043 main pointing only; simultaneous readout of all 18 detectors in each exposure'
- label: 'Bright pooled same (n=16433)'
  value: 'DOM -1.7 +/- 0.6 nJy; coeff -2.275e-06 +/- 4.576e-07'
  dim: 'Centre minus shifted mean at the same readout position, all pairs pooled (descriptive)'
- label: 'Bright pooled xmirror (n=16385)'
  value: 'DOM -1.4 +/- 0.5 nJy; coeff -2.391e-06 +/- 5.384e-07'
  dim: 'Centre minus shifted mean at the xmirror readout position, all pairs pooled (descriptive)'
- label: 'Bright pooled ymirror (n=16400)'
  value: 'DOM -0.8 +/- 0.6 nJy; coeff -1.752e-06 +/- 5.175e-07'
  dim: 'Centre minus shifted mean at the ymirror readout position, all pairs pooled (descriptive)'
- label: 'Bright pooled both (n=16418)'
  value: 'DOM -1.5 +/- 0.5 nJy; coeff -2.037e-06 +/- 4.726e-07'
  dim: 'Centre minus shifted mean at the both readout position, all pairs pooled (descriptive)'
- label: 'Detections under frozen gate'
  value: '1 pooled, 0 per-epoch (pair,mapping) groups pass; all others are bracketed limits'
  dim: 'Pooling allowed for 129/1224 groups; epoch DOM same sign in 318/1224 groups'
- label: 'Planted recovery'
  value: 'PASS (see planted_summary.txt)'
  dim: 'Stamps at planted coefficients 0, 5e-5, 2e-4 recovered with the identical estimator'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing (F062/F158)
  release: First public commissioning release (bucket as listed 2026-12-14; sibling F062/F158 compact-cache inventory for exposure metadata)
viewer_data:
  export_pill: 'In program 1043, simultaneous readout leaves per-pair electrical ghosts at measurable levels only where the fake-star controls and three-epoch stability agree; mirrored and same geometries are tabulated side by side'
reproduce:
  command: 'sh findings/code/roman-1043-crosstalk-coefficient-measurement/run_all.sh'
  files:
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/run_chain1.sh
    label: 'Wrapper running manifest, select, planted and measure in order through the gated launcher'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any program-1043 victim-detector pixel flux was measured'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/01_manifest.py
    label: 'Sample selection from the sibling 1043 F062/F158 exposure inventory (metadata only): 2 exposures per epoch and filter'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/02_select.py
    label: 'Bright, mid and faint source-target selection from Level-4 catalogues, with victim catalogue caches for contamination checks'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/03_measure.py
    label: 'Forced Level-2 aperture photometry on source detectors and at same and mirrored readout positions with shifted controls on all 17 victim detectors'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/05_planted.py
    label: 'Standalone planted-stamp recovery proof of the identical aperture estimator'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/04_fit.py
    label: 'Per-pair and per-mapping coefficient estimator, bootstrap errors, frozen detection gate, epoch-stability pooling rule, controls and slopes'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/06_fig.py
    label: 'Main coefficient figure and planted/control figure'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/07_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns'
  - path: findings/code/roman-1043-crosstalk-coefficient-measurement/gated_run.py
    label: 'Load-gated single-worker launcher (library copy)'
  - path: findings/assets/roman-1043-crosstalk-coefficient-measurement/crosstalk_1043.png
    label: 'Main figure: diff-of-medians and coefficients by mapping (pooled and per epoch), per-pair coefficient distributions, epoch stability scatter'
  - path: findings/assets/roman-1043-crosstalk-coefficient-measurement/crosstalk_1043_controls.png
    label: 'Planted recovery at coefficients 0, 5e-5 and 2e-4, and control diff-of-medians for mid, faint and saturation splits'
  - path: findings/assets/roman-1043-crosstalk-coefficient-measurement/coeff_tables.txt
    label: 'Coefficient tables: pooled-by-mapping and split estimates with bootstrap errors, gate outcomes, slopes, and the detection list'
  - path: findings/assets/roman-1043-crosstalk-coefficient-measurement/planted_summary.txt
    label: 'Planted-recovery summary with the frozen pass or fail verdict'
---

## Evidence

This entry measures simultaneous detector-to-detector electrical crosstalk in program 1043. It is the counterpart, for electrical coupling in the same exposure, of the program-1043 persistence measurement (same detector, later exposure) and of the program-1062 candidate tests that asked only whether two named difference-image candidates could be electrical ghosts. No crosstalk coefficient for any Roman program was found in the Skydex index or in project code before freezing (dedup in the dated rules). The frozen rules, including the detection gate and the epoch-pooling rule, were written on 2026-12-14 before any program-1043 victim-detector pixel flux was measured; the only program-1043 data examined before freezing were exposure times, filters and pointing centres from the sibling inventory.

The sample is fixed by algorithm from that inventory: main-pointing F062 and F158 exposures, two per epoch (E1 2026-09-20 to 2026-10-08, E2 2026-10-14 to 2026-11-06, E3 2026-11-11 to 2026-12-06), chosen as the first and the middle chronological exposure of each epoch-filter block, giving 12 exposures and 216 detector-exposures. Bright targets (AB_kron below 16, isolated, at most 6 per detector-exposure), mid controls (AB 17-18) and faint controls (AB 19-20) were taken from the Level-4 catalogues of the source detector-exposures.

## Measured

- **Coefficients by mapping (pooled, descriptive).** same: DOM -1.7 +/- 0.6 nJy, coeff -2.275e-06 +/- 4.576e-07 (n=16433); xmirror: DOM -1.4 +/- 0.5 nJy, coeff -2.391e-06 +/- 5.384e-07 (n=16385); ymirror: DOM -0.8 +/- 0.6 nJy, coeff -1.752e-06 +/- 5.175e-07 (n=16400); both: DOM -1.5 +/- 0.5 nJy, coeff -2.037e-06 +/- 4.726e-07 (n=16418). The four mappings are mutually controlling: a genuine electrical ghost appears at one readout geometry, while the other three act as controls measured on the same pixels of the same victim detectors.
- **Per-pair coefficients and the frozen gate.** All 306 ordered pairs x 4 mappings are tabulated in coeff_tables.txt (pooled per-pair table with per-epoch DOMs and coefficients, plus pooled-by-mapping, per-filter, saturation and control summaries, all with bootstrap errors); the row-level table is rebuilt by 04_fit.py from the public bucket. 1 pooled group(s) pass the full frozen detection gate: wfi18 -> wfi08 (same mapping, n=63, DOM 23.0 +/- 6.7 nJy, coeff 3.751e-05 +/- 1.427e-05). The reciprocal pair wfi08 -> wfi18 at the same mapping gives DOM -1.4 +/- 11.2 nJy and coeff -4.335e-06 (n=52), i.e. no reciprocal signal. No per-epoch group passes the gate at n at least 12. Groups that fail any arm, and pooled groups that fail the epoch-pooling rule, are bracketed limits, not detections. One passing group in 1224 tests is within the expected false-positive count from the 3-sigma arm, and the entry therefore reports this pair as a marginal bracket to be confirmed in new epochs, not as a correction.
- **Epoch stability.** Pooling across the three epochs is allowed only when all three epoch diff-of-medians are positive, none is below -2 times its bootstrap error, and the epoch coefficients are consistent (heterogeneity chi-square p above 0.01). 129 of 1224 pooled groups pass the pooling rule; the per-epoch DOM sign agrees in 318 of 1224 complete groups. Unstable pooled values are tabled as such and never headlined.
- **Controls.** Shifted-pixel medians are tabulated per mapping (expected about zero after sky subtraction, since the excess is always centre minus shifted mean). The mid and faint controls test brightness independence: a linear coefficient should not grow toward faint sources, and a diff-of-medians that does not scale with source flux argues against a genuine electrical coefficient; both are tabulated. The saturation split is tabulated the same way.
- **Planted recovery.** Real bright-star stamps scaled by planted coefficients 0, 5e-5 and 2e-4 were added to empty pixels of a victim detector in the same exposure and recovered with the identical estimator: PASS under the frozen criteria (see planted_summary.txt for the median ratios). A first run in which stamps were planted at integer pixels while the expected flux was measured at the star fractional centre failed (median ratio 0.642 at 2e-4) and is preserved at the head of planted_summary.txt; the stamp is planted at the star fractional offset in the reported run, with thresholds unchanged (dated amendment in the rules). Because it passes, detection language is used only for groups that also pass every frozen gate arm.
- **Secondary estimates.** Aperture-04 coefficients and through-origin slopes of excess against source flux are tabulated; they are never used to upgrade a primary bracket.

## Inferred

Detector-to-detector crosstalk, if present at the levels bracketed here, is a per-pair electrical property: the relevant quantity for any future ghost check is the tabulated coefficient for the specific source-victim pair and readout mapping, in the epoch in which the candidate was taken, not a program-wide average. The geometry comparison is the sharpest inference available without a hardware model: signal concentrated in one mapping family across epochs would identify the readout geometry, while signal spread evenly over same and mirrored positions, or present only in faint controls, would point to estimator systematics rather than electrical coupling. No correction to any catalogue or image is recommended from these data alone; a correction would require a pair that passes the frozen gate in at least two epochs with consistent coefficients.

## Confidence

Confidence in the sample and geometry is high: exposures, epochs and mappings were fixed by algorithm before any victim flux was measured, and every target was measured at all four mappings on all 17 other detectors of the same exposure, so the controls share the same pixels, sky and catalogue contamination as the signal positions. Confidence in individual coefficients is set by the bootstrap errors and by the agreement of the diff-of-medians, paired-difference median, symmetric-clean subset and epoch estimates, group by group in coeff_tables.txt. The planted proof validates the aperture estimator at the planted coefficient scale. Saturated bright sources have truncated aperture fluxes, which is why the saturation split is reported separately and never pooled into a headline coefficient without it.

## Left out

- Within-detector channel crosstalk (the 32 readout outputs of a single detector): not measured here; the readout-instant column geometry for that effect is described in the program-1062 candidate tests.
- Filters other than F062 and F158, and program-1043 pointings outside the main pointing: outside the frozen sample.
- A hardware coupling model (which amplifier pairs couple, and whether coefficients depend on signal level beyond the saturation split): inference beyond these brackets.
- The working row-level measurement table is not bundled; the scripts rebuild it from the public bucket and the sibling inventory.

## Open questions

- Do any passing (pair, mapping) groups repeat with consistent coefficients in new epochs outside E1-E3, which would support a per-pair correction table?
- Does the coefficient depend on filter once the same frozen estimator is run on the remaining program-1043 filters?
- Can the within-detector 32-output crosstalk be measured with the same shifted-control estimator on saturated stars in this sparse field?

## Reproduce

The attached code bundle contains the dated frozen rules, the metadata-only sample selection, the target selection from Level-4 catalogues, the standalone planted-recovery proof, the forced Level-2 photometry at same and mirrored positions with shifted controls, the coefficient fits with the frozen gate and epoch-pooling rule, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the coefficient tables and planted summary are attached as assets.
