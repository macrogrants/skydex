---
id: roman-1043-persistence-latent-template-map
name: 'Program 1043 main pointing tile-step persistence latent template maps'
short_description: 'Tile-step lag-1 latent template maps, program 1043: Sample-A primary A02 1 nJy, Sample-B days 5.2 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 persistence latent template maps for the program 1043 main pointing only (66.41 s exposures, epochs E1-E3), in the tile-step-separated geometry of the published program 1043 bracket measurement: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 first repeat of the next tile, start-to-start 34.5-35.1 min, with the elapsed bracket about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor, so the mapped latent is the combined decayed latent of the tile-A sequence), and Sample B, three cross-date tile jumps at 3.4-6.8 days, reported only as a separate days-lag bracket and never pooled with Sample A. Same-pointing repeats, the only other repeat geometry in this program, are excluded. For Sample-A saturated AB<16 predecessors (672 targets, 538 valid centre stamps) the pooled primary template from the frozen mean stack has aperture amplitude A02 1 +/- 15 nJy (normalised 0.66e-6 of predecessor psf flux), A04 -47 nJy and peak 1.5 nJy per pixel, with radial signal 0.3 (0-1 px), 0.0 (1-2 px), -0.7 (2-3 px), -2.2 (3-5 px), -3.4 (5-8 px), -0.7 (8-12 px), 1.3 (12-20 px) nJy per pixel; under the frozen detection rule (A02 over 3 bootstrap sigma and control-only A02 within 3 sigma of zero) this pooled group does not pass the rule. The Sample-A saturated AB16-18 group (the deep-fields primary definition) gives A02 -8.3 +/- 9.9 nJy and the unsaturated AB19-21 null population gives A02 3.2 +/- 9.1 nJy. Sample B (days lag) primary gives A02 5.2 +/- 34.8 nJy, a long-lag bracket only. Per-detector Sample-A primary groups pass the frozen rule in 0 of 15 measured detectors. The frozen latent-level planted test (20, 40 and 80 nJy expected) gives median ratio 1.21 (frozen band 0.80-1.25, verdict PASS as run) with a supplementary bright set at median 1.44; a differential planted diagnostic gives median 1.00. Sky subtraction here is the clipped-mean ring of the published 1043 bracket measurement, not the median ring of the deep-fields maps, and normalisation is by predecessor psf flux, as in that measurement.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 2273
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1043-persistence-latent-template-map/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes: Sample A primary, sat AB16-18 and null population (top, raw nJy) and psf-normalised Sample A and B primary (bottom), with bootstrap errors.'
  - src: findings/assets/roman-1043-persistence-latent-template-map/fig3_radial.png
    label: 'Pooled radial profiles: Sample A primary signal, Sample A null signal, Sample B primary signal and the Sample A primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-persistence-latent-template-map/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for the program 1043 tile-step geometry. Sample A primary mean stack (headline), Sample A primary median stack, Sample A saturated AB16-18 mean, Sample A unsaturated null-population mean, Sample B primary mean and Sample B primary median. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1043 main pointing F158 to F062 tile-step latent templates
- Program 1043 main pointing sampled cross-date tile jumps latent templates
summary_rows:
- label: 'Searched'
  value: '2273 targets (primary saturated AB<16, sat1618 saturated AB16-18, nullpop unsaturated AB19-21; lag-1 clean, displacement at least 20 px), 71 successor detector-images'
  dim: 'Sample A three tile steps at 34.5-35.1 min (elapsed bracket 10-11 to 35 min) plus Sample B three cross-date jumps at 3.4-6.8 days, never pooled'
- label: 'Sample-A primary template (mean stack)'
  value: 'A02 1 +/- 15 nJy, normalised 0.66e-6 of pred psf; A04 -47 nJy; peak 1.5 nJy/pixel'
  dim: 'n=538 valid centre stamps; frozen rule does not pass (control-stack A02 21.5 nJy); paired median 11.9 nJy'
- label: 'Sample-A AB subgroups of primary'
  value: 'AB<15 A02 13 +/- 7 nJy (n=262); AB15-16 A02 -11 +/- 26 nJy (n=276)'
  dim: 'Map-form counterparts of the published PR1412 brackets AB<15 DOM 20 nJy and AB15-16 DOM 10 nJy (quoted, not the headline)'
- label: 'Sample-A sat1618 and null populations'
  value: 'sat AB16-18 A02 -8.3 +/- 9.9 nJy; nullpop A02 3.2 +/- 9.1 nJy'
  dim: 'n=524 valid null centre stamps; median-stack A02 primary 10.9 nJy, nullpop 2.3 nJy'
- label: 'Sample-B days-lag bracket'
  value: 'primary A02 5.2 +/- 34.8 nJy; nullpop A02 47.1 +/- 34.7 nJy'
  dim: '3.4-6.8 day lags, same filter; long-lag bracket only, never pooled with Sample A and never in a decay ratio; 0 of 9 measured Sample-B primary detectors pass the frozen rule'
- label: 'Per-detector coverage (Sample A primary)'
  value: '0 of 15 measured detectors pass the frozen detection rule'
  dim: 'Median-stack per-detector A02 range tabulated; no detector correction recommended from pooled values'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio 1.21, stack 1.08 (band 0.80-1.25, verdict PASS); bright supplementary median 1.44, stack 1.38; differential diagnostic median 1.00'
  dim: 'n=12 frozen at 20, 40 and 80 nJy expected A02, n=12 bright, in real successor images; reported as run'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1043 bracket measurement target list (read-only); Level-2 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Tile-step lag-1 template (Sample A primary): A02 1 +/- 15 nJy mean stack; days-lag Sample B primary 5.2 +/- 34.8 nJy'
reproduce:
  command: 'sh findings/code/roman-1043-persistence-latent-template-map/run_all.sh'
  files:
  - path: findings/code/roman-1043-persistence-latent-template-map/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1043-persistence-latent-template-map/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1043-persistence-latent-template-map/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any successor pixel stamp was read for this task'
  - path: findings/code/roman-1043-persistence-latent-template-map/01_select.py
    label: 'Target selection from the published program 1043 bracket target list (lag-1 clean, tile-step displacement at least 20 px, primary, sat1618 and null populations)'
  - path: findings/code/roman-1043-persistence-latent-template-map/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, clipped-mean ring sky with successor-catalogue exclusion)'
  - path: findings/code/roman-1043-persistence-latent-template-map/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean sky ring and aperture definitions'
  - path: findings/code/roman-1043-persistence-latent-template-map/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, paired diagnostic, bootstrap errors and detection rule'
  - path: findings/code/roman-1043-persistence-latent-template-map/03b_median.py
    label: 'Median-stack diagnostic table and median template maps used in the figure'
  - path: findings/code/roman-1043-persistence-latent-template-map/04_planted.py
    label: 'Planted latent recovery: frozen latent-level set plus supplementary bright set and differential diagnostic'
  - path: findings/code/roman-1043-persistence-latent-template-map/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1043-persistence-latent-template-map/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1043-persistence-latent-template-map/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1043-persistence-latent-template-map/fig1_maps.png
    label: 'Template maps: Sample-A primary mean (headline) and median, Sample-A sat1618 and nullpop means, Sample-B primary mean and median'
  - path: findings/assets/roman-1043-persistence-latent-template-map/fig2_detectors.png
    label: 'Per-detector A02 amplitudes for Samples A and B with bootstrap errors (raw and psf-normalised)'
  - path: findings/assets/roman-1043-persistence-latent-template-map/fig3_radial.png
    label: 'Pooled radial profiles of the template maps (Sample A primary and null, Sample B primary, control stack)'
  - path: findings/assets/roman-1043-persistence-latent-template-map/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)'
---

## Evidence

The published program 1043 bracket measurement (`roman-1043-persistence-latent-measurement`, PR1412) measures forced aperture fluxes at predecessor pixels in the program 1043 main pointing, in the only separated-repeat geometry this program offers: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 first repeat of the next tile, start-to-start 34.5-35.1 min, with the predecessor pixel re-illuminated by the intervening tile-A filters so the elapsed bracket is about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor), and Sample B, three cross-date tile jumps at 3.4-6.8 days. Under its frozen bracket gate it detects saturated AB<15 (diff-of-medians 19.9 +/- 3.4 nJy, n=385) and AB15-16 (10.0 +/- 2.7 nJy, n=397) in Sample A, with lag-2 centre medians giving ratios 0.86 and 1.02 for those groups, and Sample-B days-lag brackets near zero (saturated AB<18: F062 -2 +/- 4 nJy, F158 -1 +/- 8 nJy). Within-date repeats in this program are same-pointing (displacements at most about 2.5 px over 145 pairs), so PR1412 claims no same-pointing latent flux. What PR1412 does not publish is the two-dimensional stacked latent image itself: a template map, its radial profile, or a per-detector template-map amplitude. The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`, PR1546) publishes that product for programs 1049, 1062 and 1084, not for 1043, and the per-program map follow-ups cover 1054, 1055 and 1087. This entry is the 1043 template-map product in PR1412 tile-step geometry; the PR1412 bracket amplitudes are quoted for comparison and are not the headline here.

## Measured

- **Sample (frozen before any successor pixel stamp was read for this task, dated rules in the bundle).** Pairs: PR1412 Sample A (3 tile steps, F158 to F062, all 18 detectors) and Sample B (3 cross-date jumps x 2 filters, rotating detector blocks of six), lag 1 only, never pooled. Targets: PR1412 lag-1-clean isolated predecessors with per-(pair, detector) displacement at least 20 px. Primary: saturated AB_psf<16 (the range PR1412 detected); sat1618: saturated AB16-18 (deep-fields definition verbatim); nullpop: unsaturated AB19-21. Normalisation is by predecessor psf_flux (this program's compact cache has no kron columns). No target was selected on its successor pixels in this task.
- **Stamps and stacks.** 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, sky = iteratively clipped MEAN of the 16-20.5 px ring excluding DQ/non-finite pixels and pixels within 3 px of any lag-1 successor catalogue source (the PR1412 estimator; the deep-fields maps use a median ring, stated here as a difference), DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, and the usual validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. Median stacks and the per-target paired median are diagnostics, included to link the maps to PR1412's paired-difference brackets.
- **Sample-A primary template.** Mean stack (n=538 valid centre stamps): A02 1 +/- 15 nJy, normalised 0.66e-6 of predecessor psf flux; A04 -47 nJy; peak 1.5 nJy per pixel; control-stack A02 21.5 nJy; paired per-target median 11.9 nJy; median-stack A02 10.9 nJy. Under the frozen detection rule this pooled group does not pass. Radial signal profile (mean stack, nJy per pixel) is 0.3 (0-1 px), 0.0 (1-2 px), -0.7 (2-3 px), -2.2 (3-5 px), -3.4 (5-8 px), -0.7 (8-12 px), 1.3 (12-20 px). Subgroups in map form: AB<15 A02 13 +/- 7 nJy (n=262) and AB15-16 A02 -11 +/- 26 nJy (n=276), to be compared with the PR1412 brackets for the same groups (DOM 19.9 and 10.0 nJy respectively; the map A02 is a mean-stack sum, the bracket a difference of medians, so exact equality is not expected). Elapsed-time bracket as in PR1412: about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor; the mapped latent is the combined tile-A-sequence latent, not a clean single-exposure lag-1 point.
- **Sat1618 and null populations (Sample A).** Saturated AB16-18 (deep-fields primary definition): A02 -8.3 +/- 9.9 nJy, median-stack 6.9 nJy (PR1412 found no detection in AB16-17). Unsaturated AB19-21 null: A02 3.2 +/- 9.1 nJy (n=524), median-stack 2.3 nJy; the null map shows no central template at the primary level. The null population is a real control for estimator bias at the predecessor pixel, not by itself a latent measurement.
- **Sample B (days-lag bracket).** Primary A02 5.2 +/- 34.8 nJy, nullpop A02 47.1 +/- 34.7 nJy, with per-detector Sample-B primary detection count 0 of 9 measured. At 3.4-6.8 day lags the expected latent is effectively zero under any minutes-scale decay, so Sample B is a systematics bracket in map form (compare PR1412 Sample-B brackets above), never pooled with Sample A and never used in a decay ratio.
- **Per-detector amplitudes.** Sample-A primary pooled detectors pass the frozen mean-stack rule in 0 of 15 measured detectors (median-stack range -2.1 to 32.5 nJy across detectors). Detector, pair and (in Sample B) filter are partially confounded (rotating blocks of six; Sample A is a single F158-to-F062 combination), so no hardware correction is recommended from pooled values, and per-group mean amplitudes at small n are reported with bootstrap errors and median diagnostics in the tables.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 20, 40 and 80 nJy were planted into three real successor detector-images and recovered with the stamp pipeline (12 frozen plants; 12 bright supplementary plants, 1.44 median ratio). Frozen verdict against the 0.80-1.25 band on the median ratio: median 1.21, stack ratio 1.08 (verdict PASS). The pre-frozen differential diagnostic (planted minus unplanted at the identical pixel) gives median 1.00; it does not change the frozen verdict. Single-stamp ratios at latent level are noise-dominated in individual 66.41 s images; the template stacks average that noise down over hundreds of stamps.

## Inferred

A usable tile-step latent template for the program 1043 main pointing is: in Sample A, a central concentration for saturated AB<16 predecessors with pooled mean-stack A02 1 nJy (median stack 10.9 nJy), falling to the control level beyond a few pixels in the radial profile, strongest in the AB<15 subgroup, with the AB16-18 group and the unsaturated null population at their tabulated levels; in Sample B, a days-lag bracket consistent with the tabulated near-zero amplitudes. For flagging or subtracting latents in this program, the tabulated Sample-A primary template (with its elapsed-time bracket of about 10-11 to 35 min) is the applicable form; it must not be read as a clean lag-1 decay point at 35 min, nor pooled with same-exposure-time lag-1 laws from other programs, because the predecessor pixel was re-illuminated at the same pointing between the F158 predecessor and the successor.

## Confidence

The frozen mean stack is the headline estimator and its verdict is reported as run for every group, with bootstrap errors, control-only amplitudes, median diagnostics and paired medians tabulated per group so that estimator-dependent readings are visible rather than hidden. The primary Sample-A group does not pass the frozen detection rule. The map amplitudes are consistent in scale with the PR1412 brackets for the same target selection (different estimator: mean-stack map sum versus difference of medians, and clipped-mean ring sky in both). Confidence limits are: the elapsed-time bracket (combined tile-A sequence, not a single predecessor exposure); cross-filter Sample A (F158 predecessor to F062 successor, so filter dependence is not separable); Sample B detector/filter confounding; integer-centre rounding under 0.5 px; predecessor peak fluence not measured (saturation flag and psf AB used, as PR920/PR1412); and the frozen latent-level planted verdict PASS at median 1.21 (bright supplementary 1.44), which bounds single-stamp reliability but not the stacked template, whose noise averages down over the tabulated stamp counts. No per-detector hardware correction is recommended from these data.

## Left out

- Same-pointing repeats (within-date repeats and same-tile returns, displacements at most about 2.5 px), excluded by design and stated here: a latent there sits under its own star, and PR1412 Sample C is the published displacement-only treatment of that regime.
- Lag>=2 templates (lag-1 map product only; PR1412 lag-2/lag-1 centre-median ratios 0.86 for AB<15 and 1.02 for AB15-16 are quoted, not refitted). No decay law is fitted across Samples A and B.
- The F213-last-tile-exposure pair at about 10 min (identified in PR1412 as an open question; the frozen pair list here is PR1412's, unchanged).
- Predecessor peak-pixel fluence (catalogue saturation flag and psf AB used); cross-filter latent colours; sub-pixel template structure below the integer-centre rounding.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A template for the about-10-min F213-last-exposure pair (PR1412 open question) would separate the elapsed-bracket ambiguity in Sample A.
- Lag-2 template maps on the same Sample-A tile steps would put the PR1412 lag-2 ratios in map form.
- A fluence-normalised version (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the psf-normalised templates here.

## Reproduce

The attached code bundle contains the dated frozen rules (tile-step scope, Samples A and B never pooled), the target selection from the published bracket target list, the Level-2 range-read stamp extraction with clipped-mean ring sky, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
