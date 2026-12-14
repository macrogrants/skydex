---
id: roman-1043-persistence-lag-4-template-maps
name: 'Program 1043 main pointing tile-step persistence lag-4 latent template maps'
short_description: 'Tile-step lag-4 latent template maps, program 1043: Sample-A primary lag4 A02 1 +/- 15 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-4 persistence latent template maps for the program 1043 main pointing only (66.41 s exposures, epochs E1-E3), in the tile-step-separated geometry of the published program 1043 bracket measurement (PR1412) and its lag-1 and lag-2/lag-3 template-map follow-ups: Sample A, three within-epoch tile steps (F158 last repeat of a tile to the fourth F062 exposure of the next tile, start-to-start 38.9-39.7 min from the F158 predecessor, elapsed bracket about 13-14 min since the last tile-A illumination, so the mapped latent is the combined decayed latent of the tile-A sequence), and Sample B, three cross-date tile jumps at 3.4-6.8 days (fourth same-filter repeat on the successor tile date), reported only as a separate days-lag bracket and never pooled with Sample A. Lags 1 to 3 are not re-stamped; their published template amplitudes are the references here. For Sample-A saturated AB<16 predecessors the pooled primary template mean-stack aperture amplitude A02 is 1 +/- 15 nJy at lag 4 (normalised 0.59e-6 of predecessor psf flux, n=545 valid centre stamps); under the frozen detection rule (mean A02 over 3 bootstrap sigma and control-only A02 within 3 sigma of zero) the lag-4 group does not pass the rule. Median-stack A02 is 14.8 nJy at lag 4, against published median stacks 10.9 nJy (lag 1), 12.1 nJy (lag 2) and 8.9 nJy (lag 3) (diagnostic median ratios lag4/lag1 1.36, lag4/lag2 1.23, lag4/lag3 1.67). Sample-B primary (days lag) gives A02 10.2 +/- 28.4 nJy at lag 4, a long-lag bracket only. The frozen latent-level planted test (10, 20 and 40 nJy expected, 36 plants in real lag-4 successor images) gives stack ratio 3.80 (frozen band 0.80-1.25 on the stack ratio, verdict FAIL as run), median ratio 1.52, with a supplementary bright set at median 0.83 and a differential diagnostic median 1.00. Sky subtraction here is the clipped-mean ring of the published 1043 bracket measurement, not the median ring of the deep-fields maps, and normalisation is by predecessor psf flux, as in that measurement.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 2267
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1043-persistence-lag-4-template-maps/fig2_detectors.png
    label: 'Per-detector lag-4 template amplitudes: Sample A primary, sat1618 and null populations and Sample B primary, raw top and psf-normalised bottom, with bootstrap errors.'
  - src: findings/assets/roman-1043-persistence-lag-4-template-maps/fig3_radial.png
    label: 'Pooled radial profiles at lag 4: Sample A primary, sat1618 and null signal, Sample B primary signal and the Sample A primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-persistence-lag-4-template-maps/fig1_maps.png
  figure_caption: 'Lag-4 latent template maps (centre stack minus shifted-control stack) for the program 1043 tile-step geometry, Samples A and B never pooled. Sample A lag-4 primary mean stack (headline), lag-4 primary median, lag-4 nullpop mean and Sample B lag-4 primary mean. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1043 main pointing F158 to F062 tile-step lag-4 latent templates
- Program 1043 main pointing sampled cross-date tile jumps lag-4 latent templates
summary_rows:
- label: 'Searched'
  value: '2267 kept target-lag rows of 2273 (6 excluded by the frozen lag-4 catalogue contamination tests), primary saturated AB<16, sat1618 saturated AB16-18, nullpop unsaturated AB19-21; 71 lag-4 successor detector-images'
  dim: 'Sample A three tile steps (lag 4 at 38.9-39.7 min from the F158 predecessor; elapsed bracket about 13-14 min since last tile-A light) plus Sample B three cross-date jumps at 3.4-6.8 days, never pooled across samples'
- label: 'Sample-A primary template, lag 4 (mean stack)'
  value: 'A02 1 +/- 15 nJy, normalised 0.59e-6 of pred psf; A04 -64 nJy; peak 0.9 nJy/pixel'
  dim: 'n=545 valid centre stamps; frozen rule does not pass (control-stack A02 23.5 nJy); paired median 14.3 nJy; median-stack A02 14.8 nJy'
- label: 'Lag-1, lag-2 and lag-3 references and decay diagnostics (Sample A primary)'
  value: 'lag-1 mean A02 1 +/- 15 nJy, lag-2 mean 9 +/- 9 nJy, lag-3 mean -6 +/- 18 nJy; median stacks 10.9 / 12.1 / 8.9 nJy; median ratios lag4/lag1 1.36, lag4/lag2 1.23, lag4/lag3 1.67'
  dim: 'diagnostics only, lags 1 to 3 not re-stamped; PR1412 quoted lag-2/lag-1 centre-median ratios 0.86 (AB<15) and 1.02 (AB15-16) are aperture brackets, not refit here; no decay law fitted'
- label: 'Sample-A sat1618 and null populations'
  value: 'sat AB16-18 A02 -27.8 +/- 33.1 nJy, nullpop A02 4.1 +/- 10.5 nJy'
  dim: 'median-stack A02 13.1 nJy (sat1618) and -0.2 nJy (nullpop); nullpop is a real control for estimator bias'
- label: 'Sample-A AB subgroups of primary'
  value: 'AB<15 A02 14 +/- 8 nJy (n=269), AB15-16 -11 +/- 26 nJy (n=276)'
  dim: 'map-form counterparts of the PR1412 lag-1 brackets (AB<15 DOM 19.9 nJy, AB15-16 DOM 10.0 nJy, quoted)'
- label: 'Sample-B days-lag bracket'
  value: 'primary A02 10.2 +/- 28.4 nJy, sat1618 -61.6 +/- 34.4 nJy, nullpop 62.5 +/- 43.6 nJy'
  dim: '3.4-6.8 day lags, same filter; long-lag bracket only, never pooled with Sample A and never in a decay ratio; per-detector primary pass count 0/9 measured'
- label: 'Per-detector coverage (Sample A primary)'
  value: '1 of 15 measured detectors pass the frozen rule; 1 of 85 measured groups overall pass'
  dim: 'no detector correction recommended from pooled values'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio 3.80 (band 0.80-1.25, verdict FAIL), median ratio 1.52; bright supplementary median 0.83, stack 12.32; differential diagnostic median 1.00'
  dim: 'n=36 frozen at 10, 20 and 40 nJy expected A02, n=12 bright, in real lag-4 successor images; reported as run'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1043 bracket measurement target list (read-only); Level-2 lag-4 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Tile-step lag-4 template (Sample A primary): A02 1 +/- 15 nJy mean stack; days-lag Sample B lag-4 primary 10.2 nJy'
reproduce:
  command: 'sh findings/code/roman-1043-persistence-lag-4-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/00_audit_pairs.py
    label: 'Pair audit: lag-4 successor exposure times, filters and catalogue astrometric displacements (catalogue positions only, no successor pixel flux)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-4 successor pixel stamp was read for this task'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/01_select.py
    label: 'Target selection: lag-1 map target rows carried to lag 4 with catalogue-only lag-4 contamination exclusions (successor plus all intervening lags 1 to 3)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/02_stack.py
    label: 'Level-2 range-read lag-4 successor stamp extraction (centre plus two shifted controls per target, clipped-mean ring sky with successor-catalogue exclusion)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean sky ring and aperture definitions (copied verbatim from the lag-2 map agent)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps at lag 4, aperture amplitudes, paired diagnostic, bootstrap errors and detection rule'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/03b_median.py
    label: 'Median-stack diagnostic table and median template maps used in the figure'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/03d_decay.py
    label: 'Diagnostic lag-4/lag-1, lag-4/lag-2 and lag-4/lag-3 ratios against the published lag-1 and lag-2/lag-3 template tables (Sample A only)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/04_planted.py
    label: 'Planted latent recovery at lag-4 levels: frozen stack-ratio set plus supplementary bright set and differential diagnostic'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1043-persistence-lag-4-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1043-persistence-lag-4-template-maps/fig1_maps.png
    label: 'Template maps: Sample-A lag-4 primary mean (headline) and median stacks, Sample-A lag-4 nullpop mean, Sample-B lag-4 primary mean'
  - path: findings/assets/roman-1043-persistence-lag-4-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes at lag 4 for Samples A and B with bootstrap errors (raw and psf-normalised)'
  - path: findings/assets/roman-1043-persistence-lag-4-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps at lag 4 (Sample A primary signal and control stack, Sample A null and sat1618, Sample B primary)'
  - path: findings/assets/roman-1043-persistence-lag-4-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, decay diagnostics, pair audit, planted recovery)'
---

## Evidence

The published program 1043 bracket measurement (`roman-1043-persistence-latent-measurement`, PR1412) measures forced aperture fluxes at predecessor pixels in the program 1043 main pointing, in the only separated-repeat geometry this program offers: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 exposures of the next tile, start-to-start 34.5-35.1 min at the first tile-B exposure, with the predecessor pixel re-illuminated by the intervening tile-A filters so the elapsed bracket is about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor), and Sample B, three cross-date tile jumps at 3.4-6.8 days. PR1412 detects saturated AB<15 and AB15-16 in Sample A at lag 1 and quotes lag-2/lag-1 centre-median ratios of 0.86 and 1.02 for those groups; it publishes no two-dimensional template map at any lag. The lag-1 template-map follow-up (`roman-1043-persistence-latent-template-map`, muse_1043persistencemap) publishes the 2D stacked latent image at lag 1 only, stating lag>=2 templates as not checked. The lag-2/lag-3 template maps (`roman-1043-persistence-lag-2-lag-3-template-maps`, muse_lag2maps1043) publish the 2D stacked latent images at lags 2 and 3 only, stating lag>=4 as out of scope. The deep-field lag-4 template maps (muse_lag4mapsdeep) cover programs 1049/1062/1084 only. This entry is the program 1043 lag-4 template-map product in the same tile-step geometry and with the same frozen stacking estimator; lag-1/2/3 amplitudes are quoted from their tables as decay references and are not re-measured.

## Measured

- **Sample (frozen before any lag-4 successor pixel stamp was read for this task, dated rules in the bundle).** Pairs: PR1412 Sample A (3 tile steps, F158 predecessor, all 18 detectors) carried to the fourth F062 exposure of tile B, and Sample B (3 cross-date jumps x 2 filters, rotating detector blocks of six) carried to the fourth same-filter repeat on the successor tile date; Samples A and B never pooled. Audit (times, filters and catalogue astrometry only): every lag-4 successor exists at the same 66.41 s exposure time as its predecessor, per-detector predecessor-to-successor displacements are at least 157 px, and lag-1-to-lag-4 step displacements are at most 0.93 px in median over detectors. Targets: the lag-1 map target rows (PR1412 lag-1-clean isolated predecessors, displacement at least 20 px) carried to lag 4, with frozen additional catalogue-only lag-4 contamination exclusions (6 of 2273 target-lag rows excluded; successor at 2.5 px plus all intervening lags 1, 2 and 3 at 3 px). Primary: saturated AB_psf<16 (the range PR1412 detected); sat1618: saturated AB16-18 (deep-fields definition verbatim); nullpop: unsaturated AB19-21. Normalisation is by predecessor psf_flux (this program compact cache has no kron columns). No target was selected on its lag-4 pixels in this task.
- **Stamps and stacks.** 41 by 41 px Level-2 successor stamps at the integer predecessor pixel in the lag-4 successor images, sky = iteratively clipped MEAN of the 16-20.5 px ring excluding DQ/non-finite pixels and pixels within 3 px of any lag-4 successor catalogue source (the PR1412 estimator; the deep-fields maps use a median ring, stated here as a difference), DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, and the usual validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. Median stacks and the per-target paired median are diagnostics.
- **Sample-A primary template.** Lag 4 (n=545 valid centre stamps): mean-stack A02 1 +/- 15 nJy, normalised 0.59e-6 of predecessor psf flux; A04 -64 nJy; peak 0.9 nJy per pixel; control-stack A02 23.5 nJy; paired per-target median 14.3 nJy; median-stack A02 14.8 nJy; radial signal profile (mean stack, nJy per pixel) 0.8 (0-1 px), 0.1 (1-2 px), -1.2 (2-3 px), -3.8 (3-5 px), -4.5 (5-8 px), -1.9 (8-12 px), 0.1 (12-20 px). Under the frozen detection rule this group does not pass. Elapsed bracket: lag 4 is 38.9-39.7 min from the F158 predecessor start (about 13-14 min since the last tile-A illumination ended); the mapped latent is the combined tile-A-sequence latent, not a clean single-exposure decay point. Subgroups in map form (mean stack): AB<15 A02 14 +/- 8 nJy (n=269) and AB15-16 -11 +/- 26 nJy (n=276), against the PR1412 lag-1 brackets (DOM 19.9 and 10.0 nJy) and its quoted lag-2/lag-1 centre-median ratios (0.86 and 1.02); the map A02 is a mean-stack sum, the bracket a difference of medians, so exact equality is not expected.
- **Decay diagnostics (not a decay law).** Median-stack A02 ratios (Sample A primary, this lag 4 against the lag-1 median stack 10.9 nJy, the lag-2 median stack 12.1 nJy and the lag-3 median stack 8.9 nJy): lag4/lag1 = 1.36, lag4/lag2 = 1.23, lag4/lag3 = 1.67. Mean-stack references: lag 1 1 +/- 15 nJy, lag 2 9 +/- 9 nJy, lag 3 -6 +/- 18 nJy; mean ratios are tabulated in decay_table.csv but are not interpretable where a denominator is consistent with zero. The lag-3 to lag-4 step is only about 1.37 min at about 38-40 min elapsed (about 13 min since last tile-A light), so near-unity ratios against lags 2-3 are expected for any slowly-decaying latent and these diagnostics do not fit a decay law; Sample B is never in a ratio.
- **Sat1618 and null populations (Sample A).** Saturated AB16-18: A02 -27.8 +/- 33.1 nJy (n=171), median stack 13.1 nJy. Unsaturated AB19-21 null: A02 4.1 +/- 10.5 nJy (n=528), median stack -0.2 nJy. The null populations are real controls for estimator bias at the predecessor pixel, not by themselves latent measurements.
- **Sample B (days-lag bracket).** Primary: A02 10.2 +/- 28.4 nJy (n=224), median stack -2.8 nJy; sat1618 -61.6 +/- 34.4 nJy; nullpop 62.5 +/- 43.6 nJy. Per-detector Sample-B primary pass count under the frozen rule: 0 of 9 measured. At 3.4-6.8 day lags the expected latent is effectively zero under any minutes-scale decay, so Sample B is a systematics bracket in map form, never pooled with Sample A and never used in a decay ratio.
- **Per-detector amplitudes.** Sample-A primary pooled detectors pass the frozen mean-stack rule in 1 of 15 measured detectors at lag 4. Across all 85 measured groups at lag 4 exactly 1 pass the frozen rule; any passing group is tabulated in templates_table.csv and, at this group count, a small pass count is consistent with multiple-groups false positives and is reported in the tables rather than promoted as a detector finding. Detector, pair and (in Sample B) filter are partially confounded (rotating blocks of six; Sample A is a single F158-to-F062 combination), so no hardware correction is recommended from pooled values, and per-group mean amplitudes at small n are reported with bootstrap errors and median diagnostics in the tables.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 10, 20 and 40 nJy were planted into three real lag-4 successor detector-images and recovered with the stamp pipeline (36 frozen plants; 12 bright supplementary plants, 0.83 median ratio). Frozen verdict against the 0.80-1.25 band on the STACK ratio (mean measured / mean expected; single-stamp ratios at these levels are noise-dominated in individual 66.41 s images, as frozen in advance following the lag-2/lag-4 deep levels): stack 3.80, median ratio 1.52 (verdict FAIL). The pre-frozen differential diagnostic (planted minus unplanted at the identical pixel) gives median 1.00; it does not change the frozen verdict. The bright supplementary set gives median 0.83 and stack 12.32 against the median-ratio band, reported separately as run.

## Inferred

A usable tile-step latent template at lag 4 for the program 1043 main pointing is: in Sample A, a central concentration for saturated AB<16 predecessors with pooled mean-stack A02 1 nJy at lag 4 (median stack 14.8 nJy; lag-1/2/3 mean stacks 1 / 9 / -6 nJy for comparison), falling to the control level beyond a few pixels in the radial profile, with the AB16-18 group and the unsaturated null populations at their tabulated levels; in Sample B, a days-lag bracket consistent with the tabulated amplitude. For flagging or subtracting latents in this program at the fourth separated successor, the tabulated Sample-A primary template (with its elapsed bracket of about 13-14 min since the last tile-A illumination) is the applicable form; it must not be read as a clean lag-4 decay point at about 40 min, nor pooled with same-exposure-time lag laws from other programs, because the predecessor pixel was re-illuminated at the same pointing between the F158 predecessor and the tile-B successors, and the lag-3 to lag-4 step within tile B is only about 1.37 min.

## Confidence

The frozen mean stack is the headline estimator and its verdict is reported as run for every group, with bootstrap errors, control-only amplitudes, median diagnostics and paired medians tabulated per group so that estimator-dependent readings are visible rather than hidden. The primary Sample-A group does not pass the frozen detection rule at lag 4. The map amplitudes are consistent in scale with the lag-1/2/3 templates and PR1412 brackets for the same target selection where the estimators overlap. Confidence limits are: the elapsed-time bracket (combined tile-A sequence, not a single predecessor exposure); cross-filter Sample A (F158 predecessor to F062 successor, so filter dependence is not separable); Sample B detector/filter confounding; integer-centre rounding under 0.5 px; predecessor peak fluence not measured (saturation flag and psf AB used, as PR920/PR1412); and the frozen latent-level planted verdict FAIL at stack 3.80 (median 1.52, bright supplementary median 0.83), which bounds single-stamp reliability but not the stacked templates, whose noise averages down over the tabulated stamp counts. No per-detector hardware correction is recommended from these data. Lag-1/2/3 templates are quoted from their measurements, not re-measured, so lag-4 ratios inherit those measurements estimator and target validity at their lags.

## Left out

- Same-pointing repeats as a predecessor-successor separation (within-date repeats and same-tile returns, displacements at most about 2.5 px), excluded by design and stated here: a latent there sits under its own star, and PR1412 Sample C is the published displacement-only treatment of that regime. The lag-4 successors measured here are separated tile-step repeats (predecessor displacement at least 157 px; lag-1-to-lag-4 steps at most about 0.9 px in median).
- Lags 1, 2 and 3 (not re-stamped; published/draft tables are the references) and lag >= 5 repeats, which switch filter and/or visit in these blocks and are out of the frozen scope.
- The F213-last-tile-exposure pair at about 10 min (identified in PR1412 as an open question; the frozen pair list here is PR1412s, unchanged).
- Predecessor peak-pixel fluence (catalogue saturation flag and psf AB used); cross-filter latent colours; sub-pixel template structure below the integer-centre rounding.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A template for the about-10-min F213-last-exposure pair (PR1412 open question) would separate the elapsed-bracket ambiguity in Sample A.
- A fluence-normalised version (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the psf-normalised templates here.
- Whether the lag-4 level follows the lag-1 to lag-3 median sequence under a common estimator at a future common re-measurement (not done here, by the frozen lag-4-only scope).

## Reproduce

The attached code bundle contains the dated frozen rules (tile-step scope, Samples A and B never pooled), the pair audit, the target selection from the published lag-1 map target list with lag-4 contamination exclusions, the Level-2 range-read stamp extraction with clipped-mean ring sky, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay diagnostics against the lag-1 and lag-2/lag-3 tables, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
