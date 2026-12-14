---
id: roman-1061-crosstalk-coefficient-measurement
name: 'Roman WFI detector-to-detector crosstalk in program 1061: per-pair coefficients at four readout mappings'
short_description: 'Program 1061 crosstalk: per-detector-pair coefficients at four readout mappings vs shifted controls'
claim: 'Measurement and bracketed limits only; no new source is claimed. Forced aperture photometry on simultaneous Level-2 exposures in program 1061 (20 exposures: 5 imaging filters F062/F106/F146/F158/F213 x 4 chronological selections per filter, 2026-10-26T21:01:45.493 to 2026-10-27T03:48:00.226; 3535 catalogue source targets, 2095 of them bright AB<16) measures, for every ordered detector pair and each of four candidate readout mappings (same, x-mirrored, y-mirrored, both-mirrored), the victim excess (victim aperture flux minus the mean of two shifted controls at +37,-29 and -29,+41 px) divided by the source flux. Frozen gate per pair-mapping: at least 20 clean rows, diff-of-medians and paired and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, and positive symmetric-clean DOM. 0 of 1224 pair-mapping groups pass (1224 have n at least 20): none. Per-pair-by-filter groups with the identical gate: 0 of 6120 pass (604 have n at least 20). Pooled by mapping (bright): same (coeff -5.48e-07 +/- 1.81e-07, DOM -0 +/- 0 nJy, n=23509, gate=False); xmirror (coeff -7.91e-07 +/- 1.36e-07, DOM -0 +/- 0 nJy, n=23722, gate=False); ymirror (coeff -6.86e-07 +/- 1.56e-07, DOM -0 +/- 0 nJy, n=23465, gate=False); both (coeff -6.83e-07 +/- 1.65e-07, DOM -0 +/- 0 nJy, n=23520, gate=False). Per-filter, per-half, saturation and AB-bin coefficients use the identical gate and are tabulated; the faint AB 19-20 and mid AB 17-18 source controls and the shifted controls are reported alongside. Planted ghosts (real bright stamps scaled by 0, 5e-5 and 2e-4 into a victim image) recovered with median ratio 1.00 at 2e-4 and 0.91 pooled nonzero (frozen PASS=True); detections are claimed only because that test passes. Within-detector channel crosstalk and GRISM-mode crosstalk are not measured here.'
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
batch_count: 3535
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-crosstalk-coefficient-measurement/crosstalk_splits.png
    label: 'Coefficient splits by filter, half and source-sample control for the four candidate readout mappings, with bootstrap errors.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1061-crosstalk-coefficient-measurement/crosstalk_1061.png
  figure_caption: 'Per-detector-pair median crosstalk coefficients (x1e4) for bright sources in program 1061, one panel per candidate readout mapping (same, x-mirrored, y-mirrored, both). Black dots mark pair-mappings passing the frozen detection gate. The victim excess is always measured against two shifted controls on the victim detector.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061 (Abell 3128)
- Companion measurement in other programs: program 1007, bulge and Kepler-tile crosstalk agents (distinct fields; no data pooled here)
summary_rows:
- label: 'Searched'
  value: '20 exposures (5 imaging filters x 4 chronological selections), 360 detector-exposures, 3535 targets'
  dim: '306 ordered detector pairs x 4 mappings; all 18 detectors simultaneous'
- label: 'Pair-mapping detections (frozen gate)'
  value: '0 of 1224 groups (1224 with n>=20)'
  dim: 'None pass; all are bracketed limits'
- label: 'Pair-by-filter detections (frozen gate)'
  value: '0 of 6120 groups (604 with n>=20)'
  dim: 'Identical estimator and gate per filter'
- label: 'Pooled coeff, same mapping'
  value: 'coeff -5.48e-07 +/- 1.81e-07, DOM -0 +/- 0 nJy, n=23509, gate=False'
  dim: 'Victim excess over shifted-control mean, divided by source flux'
- label: 'Pooled coeff, xmirror / ymirror / both'
  value: 'xmirror (coeff -7.91e-07 +/- 1.36e-07, DOM -0 +/- 0 nJy, n=23722, gate=False); ymirror (coeff -6.86e-07 +/- 1.56e-07, DOM -0 +/- 0 nJy, n=23465, gate=False); both (coeff -6.83e-07 +/- 1.65e-07, DOM -0 +/- 0 nJy, n=23520, gate=False)'
  dim: 'Mirrored mappings are mutually controlling geometries'
- label: 'Planted recovery'
  value: 'median ratio 1.00 at 2e-4; pooled nonzero 0.91; PASS=True'
  dim: 'Real bright stamps scaled into an empty victim image'
- label: 'Controls'
  value: 'faint/mid source samples and shifted controls tabulated; pooled shifted median 0 nJy'
  dim: 'Identical estimator on AB 17-18 and AB 19-20 sources'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 (Abell 3128 field); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'All 306 ordered detector pairs are tabulated for four mappings in tables.txt; a pair-mapping is a detection only if it passes every frozen gate arm'
reproduce:
  command: 'sh findings/code/roman-1061-crosstalk-coefficient-measurement/run_all.sh'
  files:
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any victim-detector flux was measured'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/01_manifest.py
    label: 'Sample manifest from the read-only program-1061 exposure inventory (20 exposures, 5 imaging filters x 4 chronological selections)'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/02_select.py
    label: 'Source-target selection by filter, half and saturation/AB sample from Level-4 catalogues'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/03_measure.py
    label: 'Forced Level-2 photometry at source, all four victim mappings and shifted controls, for all 306 ordered detector pairs'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/05_planted.py
    label: 'Planted-ghost recovery proof of the estimator at known coefficients 0, 5e-5 and 2e-4'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/04_fit.py
    label: 'Per-pair, per-pair-by-filter, per-filter, per-half and control coefficients with bootstrap errors and the frozen gate'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/06_fig.py
    label: 'Coefficient heatmap and split figures'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/07_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/ap.py
    label: 'Shared aperture photometry used by the measurement and the planted test'
  - path: findings/code/roman-1061-crosstalk-coefficient-measurement/gated_run.py
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/assets/roman-1061-crosstalk-coefficient-measurement/crosstalk_1061.png
    label: 'Main figure: per-detector-pair median coefficients x1e4 for the four readout mappings, frozen-gate passes dotted'
  - path: findings/assets/roman-1061-crosstalk-coefficient-measurement/crosstalk_splits.png
    label: 'Coefficient splits by filter, half and source-sample control for the four mappings'
  - path: findings/assets/roman-1061-crosstalk-coefficient-measurement/tables.txt
    label: 'Pooled, per-pair, per-pair-by-filter (compact), per-filter, per-half, saturation, AB-bin and aper04 coefficients with bootstrap errors and frozen gate outcomes'
---

## Evidence

All 18 WFI detectors are read out together in every exposure, so an electrical signal from a bright source on one detector could appear at the corresponding readout position on another. The project previously tested this geometry only as a vetting check for two individual program-1062 candidates (D1062_017/018); no coefficient census on program 1061 exists, and that vetting measured no coefficient. This entry measures the coefficient c(source->victim) = victim ghost flux / source flux for all 306 ordered detector pairs, at the four candidate readout mappings (same pixel, x-mirrored 4087-x, y-mirrored 4087-y, both), because the detectors are not all mounted the same way round. Each victim measurement is paired with shifted controls at +37,-29 and -29,+41 px on the same victim detector, and the three non-geometric mappings act as mutual controls for whichever mapping is physical. The sample is frozen (program 1061 exposure inventory only): 5 imaging filters (F062/F106/F146/F158/F213) x 4 chronological selections per filter (20 exposures, 360 detector-exposures), with bright AB<16 primary sources and AB 17-18 / 19-20 control sources selected from Level-4 catalogues before any victim flux was measured. GRISM exposures are excluded (dispersed traces are not point-source images).

Dedup: crosstalk coefficient measurements exist or are in preparation for other programs (1007, bulge, Kepler tile) by sibling agents; none uses program 1061 data, and no 1061 crosstalk entry was on Skydex (index checked 2026-12-14, zero crosstalk findings). The 1062 candidate test is transient vetting, not a coefficient census. Persistence/latent coupling is a same-detector, later-exposure mechanism and is not measured or pooled here.

## Measured

- **Per-pair coefficients.** For each pair-mapping the estimator is the median ratio of (victim aperture flux minus shifted-control mean) to source aperture flux over clean rows, with a seeded bootstrap error; the diff-of-medians and its bootstrap error, the paired median, and the symmetric-clean DOM are tabulated for all 1224 groups in tables.txt. The frozen detection gate (n>=20 clean, DOM, paired and coefficient medians positive, DOM over 3 bootstrap sigma, coefficient over 2 bootstrap sigma, symmetric-clean DOM positive) is passed by 0 groups: none. The remaining groups are bracketed limits at the tabulated levels, and every coefficient is printed whether or not its group passes.
- **Per-pair coefficients by filter.** The identical estimator and gate are tabulated for every (source, victim, mapping, filter) group: 0 of 6120 groups pass (604 have n at least 20; compact lines for groups with n>=1 are in tables.txt, full values in the work table rebuilt by 04_fit.py). No per-filter split is headlined unless it passes the same gate.
- **Pooled by mapping.** Same: coeff -5.48e-07 +/- 1.81e-07, DOM -0 +/- 0 nJy, n=23509, gate=False. X-mirrored: coeff -7.91e-07 +/- 1.36e-07, DOM -0 +/- 0 nJy, n=23722, gate=False. Y-mirrored: coeff -6.86e-07 +/- 1.56e-07, DOM -0 +/- 0 nJy, n=23465, gate=False. Both-mirrored: coeff -6.83e-07 +/- 1.65e-07, DOM -0 +/- 0 nJy, n=23520, gate=False.
- **Per-filter and per-half splits.** Coefficients by filter (5), by chronological half (early selections 0-1 vs late 2-3 per filter), by individual selection index, by saturation and by AB bin use the identical estimator and gate and are in tables.txt; the figure shows all four mappings for each split.
- **Controls.** Shifted-control medians are tabulated pooled and per group (pooled shifted median 0 nJy on clean bright rows). The mid (AB 17-18) and faint (AB 19-20) source samples, run through the identical estimator, test flux scaling: a genuine electrical coefficient is brightness-independent in ratio and scales in DOM with source flux. Saturation splits (catalogue bit 2 and pixel DQ) are tabulated separately.
- **Planted recovery.** Real bright-star stamps scaled by 0, 5e-5 and 2e-4 were added at catalogue-clear pixels of a victim detector in the same exposure and recovered with the identical aperture/shift estimator: median recovered/expected 1.00 at 2e-4, 0.91 pooled nonzero, frozen PASS=True. The planted test passes, so pass-gate detections above are not an artefact of the estimator.

## Inferred

Where a pair-mapping passes every frozen arm including the symmetric-clean and (for the pooled groups) control-sample comparisons, its median ratio is the crosstalk coefficient for that ordered pair at that readout geometry in program 1061 at the stated bootstrap level. Where it does not, the tabulated coefficient and DOM are limits: crosstalk at the headline level is excluded for that pair-mapping under these exposures and source brightnesses. The pattern across the four mappings (which geometry, if any, carries the pooled signal) is itself the measurement of the readout correspondence; no mapping was selected post hoc per pair. No per-pair correction is recommended for pipeline use from these data beyond the tabulated values.

## Confidence

Confidence is exactly the frozen gate outcome per group, backed by the shifted controls, the mirrored-geometry mutual controls, the brightness controls, and the planted proof. 1224 pair-mapping tests (plus the per-pair-by-filter groups) are reported with a 3-sigma DOM arm, so of order one false pass is expected under the null among the pooled tests; the count of passes is stated against that expectation in tables.txt and no threshold was changed after seeing the results.

## Left out

- Within-detector channel crosstalk (the 32 readout outputs of a single detector) is not measured here.
- GRISM-mode exposures are excluded: dispersed spectra do not follow the point-source ghost geometry tested here.
- Peak-pixel (single-readout-sample) coefficients are tabulated only as the secondary aperture-04 diagnostics in the scripts; the headline coefficient is the aperture ratio.
- Other programs, other nights, and persistence/latent coupling (a later-exposure, same-detector effect) are not pooled; program 1061 imaging here is a single visit, so night-to-night stability is not checked.

## Open questions

- Do the passing pairs form a pattern consistent with the focal-plane readout electronics (shared SIDECAR/ASICS groups), and does the same mapping win in programs with saturated-star fields?
- A Level-1 ramp study would separate a readout-sample coefficient from any charge-domain coupling.

## Reproduce

The attached code bundle contains the dated frozen rules, the sample manifest, the catalogue target selection, the forced Level-2 photometry at all four mappings with shifted controls, the planted-ghost proof, the coefficient fits with bootstrap errors and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the full per-pair and per-pair-by-filter coefficient tables are in tables.txt.
