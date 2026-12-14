---
id: roman-1043-persistence-lag-2-lag-3-template-maps
name: 'Program 1043 main pointing tile-step persistence lag-2/lag-3 latent template maps'
short_description: 'Tile-step lag-2/lag-3 latent template maps, program 1043: Sample-A primary lag2 A02 9 nJy, lag3 -6 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 persistence latent template maps for the program 1043 main pointing only (66.41 s exposures, epochs E1-E3), in the tile-step-separated geometry of the published program 1043 bracket measurement and its lag-1 template-map follow-up: Sample A, three within-epoch tile steps (F158 last repeat of a tile to the second and third F062 exposures of the next tile, start-to-start 36.2-37.0 min at lag 2 and 37.6-38.4 min at lag 3 from the F158 predecessor, elapsed bracket about 10-13 min since the last tile-A illumination, so the mapped latent is the combined decayed latent of the tile-A sequence), and Sample B, three cross-date tile jumps at 3.4-6.8 days (second and third same-filter repeats on the successor tile date), reported only as a separate days-lag bracket and never pooled with Sample A; samples and lags are never pooled. Lag 1 is not re-stamped; its published template amplitudes are the reference here. For Sample-A saturated AB<16 predecessors the pooled primary template mean-stack aperture amplitude A02 is 9 +/- 9 nJy at lag 2 (normalised 3.95e-6 of predecessor psf flux, n=543 valid centre stamps) and -6 +/- 18 nJy at lag 3 (normalised -1.90e-6, n=541); under the frozen detection rule (A02 over 3 bootstrap sigma and control-only A02 within 3 sigma of zero) the lag-2 group does not pass the rule and the lag-3 group does not pass the rule. Median-stack A02 values are 12.1 nJy (lag 2) and 8.9 nJy (lag 3), against the published lag-1 median stack 10.9 nJy (diagnostic decay ratios 1.11 and 0.81). Sample-B primary (days lag) gives A02 21.5 +/- 32.1 nJy at lag 2 and 24.1 +/- 37.5 nJy at lag 3, long-lag brackets only. The frozen latent-level planted test (10, 20 and 40 nJy expected, 36 plants in real lag-2 successor images) gives stack ratio 2.47 (frozen band 0.80-1.25 on the stack ratio, verdict FAIL as run), median ratio 0.71, with a supplementary bright set at median 1.77 and a differential diagnostic median 1.00. Sky subtraction here is the clipped-mean ring of the published 1043 bracket measurement, not the median ring of the deep-fields maps, and normalisation is by predecessor psf flux, as in that measurement.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 4537
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2/lag-3 template amplitudes: Sample A and B primary (raw top, psf-normalised bottom) and Sample A lag-2 null population, with bootstrap errors.'
  - src: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag: Sample A lag-2 and lag-3 primary signal, Sample A lag-2 null signal, Sample B lag-2 and lag-3 primary signal and the Sample A lag-2 primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 latent template maps (centre stack minus shifted-control stack) for the program 1043 tile-step geometry, Samples A and B never pooled. Sample A lag-2 primary mean stack (headline), lag-2 primary median, lag-2 nullpop mean, lag-3 primary mean, lag-3 primary median, lag-3 nullpop mean, Sample B lag-2 primary mean and Sample B lag-3 primary mean. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1043 main pointing F158 to F062 tile-step lag-2 and lag-3 latent templates
- Program 1043 main pointing sampled cross-date tile jumps lag-2 and lag-3 latent templates
summary_rows:
- label: 'Searched'
  value: '4537 kept target-lag rows of 4546 (9 excluded by the frozen lag-L catalogue contamination tests), primary saturated AB<16, sat1618 saturated AB16-18, nullpop unsaturated AB19-21; 142 lag-2/lag-3 successor detector-images'
  dim: 'Sample A three tile steps (lag 2 at 36.2-37.0 min, lag 3 at 37.6-38.4 min from the F158 predecessor; elapsed bracket 10-13 min since last tile-A light) plus Sample B three cross-date jumps at 3.4-6.8 days, never pooled across samples or lags'
- label: 'Sample-A primary template, lag 2 (mean stack)'
  value: 'A02 9 +/- 9 nJy, normalised 3.95e-6 of pred psf; A04 31 nJy; peak 2.8 nJy/pixel'
  dim: 'n=543 valid centre stamps; frozen rule does not pass (control-stack A02 12.6 nJy); paired median 8.3 nJy; median-stack A02 12.1 nJy'
- label: 'Sample-A primary template, lag 3 (mean stack)'
  value: 'A02 -6 +/- 18 nJy, normalised -1.90e-6 of pred psf; A04 -93 nJy; peak 0.9 nJy/pixel'
  dim: 'n=541 valid centre stamps; frozen rule does not pass (control-stack A02 27.3 nJy); paired median 10.4 nJy; median-stack A02 8.9 nJy'
- label: 'Lag-1 reference and decay diagnostics (Sample A primary)'
  value: 'published lag-1 mean-stack A02 1 +/- 15 nJy, median stack 10.9 nJy; median-stack lag2/lag1 1.11, lag3/lag1 0.81'
  dim: 'diagnostics only, lag 1 not re-stamped; PR1412 quoted lag-2/lag-1 centre-median ratios 0.86 (AB<15) and 1.02 (AB15-16) are aperture brackets, not refit here; no decay law fitted'
- label: 'Sample-A sat1618 and null populations'
  value: 'lag 2: sat AB16-18 A02 -51.3 +/- 42.5 nJy, nullpop A02 -1.7 +/- 10.1 nJy; lag 3: sat1618 -46.8 +/- 39.5 nJy, nullpop -0.9 +/- 14.1 nJy'
  dim: 'median-stack A02 lag 2 primary 12.1 nJy, lag 3 8.9 nJy; nullpop is a real control for estimator bias'
- label: 'Sample-A AB subgroups of primary'
  value: 'lag 2: AB<15 A02 6 +/- 9 nJy (n=265), AB15-16 12 +/- 15 nJy (n=278); lag 3: AB<15 10 +/- 7 nJy, AB15-16 -22 +/- 31 nJy'
  dim: 'map-form counterparts of the PR1412 lag-1 brackets (AB<15 DOM 19.9 nJy, AB15-16 DOM 10.0 nJy, quoted)'
- label: 'Sample-B days-lag bracket'
  value: 'lag 2 primary A02 21.5 +/- 32.1 nJy, nullpop 44.7 +/- 32.7 nJy; lag 3 primary 24.1 +/- 37.5 nJy, nullpop 34.6 +/- 32.9 nJy'
  dim: '3.4-6.8 day lags, same filter; long-lag bracket only, never pooled with Sample A and never in a decay ratio; per-detector primary pass counts lag 2 0/9, lag 3 0/9 measured'
- label: 'Per-detector coverage (Sample A primary)'
  value: 'lag 2: 0 of 15 measured detectors pass the frozen rule; lag 3: 1 of 15'
  dim: 'no detector correction recommended from pooled values'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio 2.47 (band 0.80-1.25, verdict FAIL), median ratio 0.71; bright supplementary median 1.77, stack 1.42; differential diagnostic median 1.00'
  dim: 'n=36 frozen at 10, 20 and 40 nJy expected A02, n=12 bright, in real lag-2 successor images; reported as run'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1043 bracket measurement target list (read-only); Level-2 lag-2/lag-3 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Tile-step lag-2 template (Sample A primary): A02 9 +/- 9 nJy mean stack; lag 3 -6 +/- 18 nJy; days-lag Sample B lag-2 primary 21.5 nJy'
reproduce:
  command: 'sh findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/00_audit_pairs.py
    label: 'Pair audit before freezing: successor exposure times, filters and catalogue astrometric displacements for lag 2 and lag 3'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-2/lag-3 successor pixel stamp was read for this task'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/01_select.py
    label: 'Target selection: lag-1 map target rows carried to lag 2 and lag 3 with catalogue-only lag-L contamination exclusions'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/02_stack.py
    label: 'Level-2 range-read lag-2/lag-3 successor stamp extraction (centre plus two shifted controls per target, clipped-mean ring sky with successor-catalogue exclusion)'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean sky ring and aperture definitions (copied verbatim from the lag-1 map agent)'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps per lag, aperture amplitudes, paired diagnostic, bootstrap errors and detection rule'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/03b_median.py
    label: 'Median-stack diagnostic table and median template maps used in the figure'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/03d_decay.py
    label: 'Diagnostic lag-L/lag-1 ratios against the published lag-1 template tables'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/04_planted.py
    label: 'Planted latent recovery at lag-2 levels: frozen stack-ratio set plus supplementary bright set and differential diagnostic'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1043-persistence-lag-2-lag-3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig1_maps.png
    label: 'Template maps: Sample-A lag-2 and lag-3 primary mean (headline) and median stacks, Sample-A lag-2 and lag-3 nullpop means, Sample-B lag-2 and lag-3 primary means'
  - path: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes by lag for Samples A and B with bootstrap errors (raw and psf-normalised)'
  - path: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps by lag (Sample A primary signal and control stack, Sample A lag-2 null, Sample B primary)'
  - path: findings/assets/roman-1043-persistence-lag-2-lag-3-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, decay diagnostics, pair audit, planted recovery)'
---

## Evidence

The published program 1043 bracket measurement (`roman-1043-persistence-latent-measurement`, PR1412) measures forced aperture fluxes at predecessor pixels in the program 1043 main pointing, in the only separated-repeat geometry this program offers: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 exposures of the next tile, start-to-start 34.5-35.1 min at the first tile-B exposure, with the predecessor pixel re-illuminated by the intervening tile-A filters so the elapsed bracket is about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor), and Sample B, three cross-date tile jumps at 3.4-6.8 days. PR1412 detects saturated AB<15 and AB15-16 in Sample A at lag 1 and quotes lag-2/lag-1 centre-median ratios of 0.86 and 1.02 for those groups; it publishes no two-dimensional template map at any lag and no lag-3 measurement. The lag-1 template-map follow-up (`roman-1043-persistence-latent-template-map`, muse_1043persistencemap) publishes the 2D stacked latent image at lag 1 only, stating lag>=2 templates as not checked. The deep-field lag-2/lag-3 template maps (muse_lag2mapsdeep) cover programs 1049/1062/1084 only. This entry is the program 1043 lag-2/lag-3 template-map product in the same tile-step geometry and with the same frozen stacking estimator; lag-1 amplitudes are quoted from the published lag-1 tables as the decay reference and are not re-measured.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel stamp was read for this task, dated rules in the bundle).** Pairs: PR1412 Sample A (3 tile steps, F158 predecessor, all 18 detectors) carried to the second and third F062 exposures of tile B, and Sample B (3 cross-date jumps x 2 filters, rotating detector blocks of six) carried to the second and third same-filter repeats on the successor tile date; Samples A and B never pooled, lags never pooled. Audit (times, filters and catalogue astrometry only): every lag-2/lag-3 successor exists at the same 66.41 s exposure time as its predecessor, per-detector predecessor-to-successor displacements are at least 157 px, and lag-1-to-lag-L step displacements are at most about 1 px. Targets: the lag-1 map target rows (PR1412 lag-1-clean isolated predecessors, displacement at least 20 px) carried to each lag, with frozen additional catalogue-only lag-L contamination exclusions (9 of 4546 target-lag rows excluded). Primary: saturated AB_psf<16 (the range PR1412 detected); sat1618: saturated AB16-18 (deep-fields definition verbatim); nullpop: unsaturated AB19-21. Normalisation is by predecessor psf_flux (this program's compact cache has no kron columns). No target was selected on its lag-2/lag-3 pixels in this task.
- **Stamps and stacks.** 41 by 41 px Level-2 successor stamps at the integer predecessor pixel in the lag-2 and lag-3 successor images, sky = iteratively clipped MEAN of the 16-20.5 px ring excluding DQ/non-finite pixels and pixels within 3 px of any lag-L successor catalogue source (the PR1412 estimator; the deep-fields maps use a median ring, stated here as a difference), DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, and the usual validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. Median stacks and the per-target paired median are diagnostics.
- **Sample-A primary templates.** Lag 2 (n=543 valid centre stamps): mean-stack A02 9 +/- 9 nJy, normalised 3.95e-6 of predecessor psf flux; A04 31 nJy; peak 2.8 nJy per pixel; control-stack A02 12.6 nJy; paired per-target median 8.3 nJy; median-stack A02 12.1 nJy; radial signal profile (mean stack, nJy per pixel) 1.1 (0-1 px), 1.0 (1-2 px), 1.0 (2-3 px), -0.2 (3-5 px), -0.3 (5-8 px), 1.7 (8-12 px), 2.8 (12-20 px). Under the frozen detection rule this group does not pass. Lag 3 (n=541): A02 -6 +/- 18 nJy (normalised -1.90e-6), median-stack 8.9 nJy, paired median 10.4 nJy; frozen rule does not pass. Radial lag-3 signal: 0.3 (0-1 px), -0.8 (1-2 px), -1.7 (2-3 px), -2.9 (3-5 px), -5.3 (5-8 px), -2.9 (8-12 px), -0.3 (12-20 px). Elapsed-time brackets: lag 2 is 36.2-37.0 min from the F158 predecessor start (about 10.2-11.6 min since the last tile-A illumination ended), lag 3 is 37.6-38.4 min (about 11.6-13.0 min); the mapped latent at both lags is the combined tile-A-sequence latent, not a clean single-exposure decay point. Subgroups in map form (mean stack): lag 2 AB<15 A02 6 +/- 9 nJy (n=265) and AB15-16 12 +/- 15 nJy (n=278); lag 3 AB<15 10 +/- 7 nJy and AB15-16 -22 +/- 31 nJy, against the PR1412 lag-1 brackets (DOM 19.9 and 10.0 nJy) and its quoted lag-2/lag-1 centre-median ratios (0.86 and 1.02); the map A02 is a mean-stack sum, the bracket a difference of medians, so exact equality is not expected.
- **Decay diagnostics (not a decay law).** Median-stack A02 ratios against the published lag-1 median stack (10.9 nJy, Sample A primary): lag 2/lag 1 = 1.11, lag 3/lag 1 = 0.81. Mean-stack ratios against the published lag-1 mean stack (1 +/- 15 nJy, itself not a detection) are tabulated in decay_table.csv but are not interpretable as decay ratios, because the lag-1 mean denominator is consistent with zero. The lag-1 -> lag-2 step is only about 1.7-1.9 min at about 35 min elapsed (about 10-12 min since last tile-A light), and lag-2 -> lag-3 a further 1.37 min, so near-unity ratios are expected for any slowly-decaying latent and these diagnostics do not fit a decay law; Sample B is never in a ratio.
- **Sat1618 and null populations (Sample A).** Saturated AB16-18: lag 2 A02 -51.3 +/- 42.5 nJy, lag 3 -46.8 +/- 39.5 nJy (PR1412 found no lag-1 detection in AB16-17). Unsaturated AB19-21 null: lag 2 A02 -1.7 +/- 10.1 nJy (n=524), lag 3 -0.9 +/- 14.1 nJy (n=523); median stacks -0.2 and -2.9 nJy. The null populations are real controls for estimator bias at the predecessor pixel, not by themselves latent measurements.
- **Sample B (days-lag bracket).** Primary: lag 2 A02 21.5 +/- 32.1 nJy (n=224), lag 3 24.1 +/- 37.5 nJy (n=224); nullpop lag 2 44.7 +/- 32.7 nJy, lag 3 34.6 +/- 32.9 nJy. Per-detector Sample-B primary pass counts under the frozen rule: lag 2 0 of 9 measured, lag 3 0 of 9. At 3.4-6.8 day lags the expected latent is effectively zero under any minutes-scale decay, so Sample B is a systematics bracket in map form at both lags, never pooled with Sample A and never used in a decay ratio.
- **Per-detector amplitudes.** Sample-A primary pooled detectors pass the frozen mean-stack rule in 0 of 15 measured detectors at lag 2 and 1 of 15 at lag 3. Across all 171 measured groups at lags 2-3 exactly one group passes the frozen rule (Sample A lag-3 primary, detector wfi03: A02 23.0 +/- 7.2 nJy, n=36); with 171 measured groups a single pass is consistent with multiple-groups false positives and is reported unclaimed, not as a detector finding. Detector, pair and (in Sample B) filter are partially confounded (rotating blocks of six; Sample A is a single F158-to-F062 combination), so no hardware correction is recommended from pooled values, and per-group mean amplitudes at small n are reported with bootstrap errors and median diagnostics in the tables.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 10, 20 and 40 nJy were planted into three real lag-2 successor detector-images and recovered with the stamp pipeline (36 frozen plants; 12 bright supplementary plants, 1.77 median ratio). Frozen verdict against the 0.80-1.25 band on the STACK ratio (mean measured / mean expected; single-stamp ratios at these levels are noise-dominated in individual 66.41 s images, as frozen in advance following the deep-field lag-2 levels): stack 2.47, median ratio 0.71 (verdict FAIL). The pre-frozen differential diagnostic (planted minus unplanted at the identical pixel) gives median 1.00; it does not change the frozen verdict. The bright supplementary set gives median 1.77 and stack 1.42 against the median-ratio band, reported separately as run.

## Inferred

A usable tile-step latent template at lag 2 and lag 3 for the program 1043 main pointing is: in Sample A, a central concentration for saturated AB<16 predecessors with pooled mean-stack A02 9 nJy at lag 2 and -6 nJy at lag 3 (median stacks 12.1 and 8.9 nJy; published lag-1 mean stack 1 nJy for comparison), falling to the control level beyond a few pixels in the radial profiles, with the AB16-18 group and the unsaturated null populations at their tabulated levels; in Sample B, days-lag brackets at both lags consistent with the tabulated amplitudes. For flagging or subtracting latents in this program at the second and third separated successors, the tabulated Sample-A primary templates (with their elapsed brackets of about 10-12 min at lag 2 and 12-13 min at lag 3 since the last tile-A illumination) are the applicable form; they must not be read as clean lag-2/lag-3 decay points at 36-38 min, nor pooled with same-exposure-time lag laws from other programs, because the predecessor pixel was re-illuminated at the same pointing between the F158 predecessor and the tile-B successors, and the lag-1 -> lag-2 -> lag-3 steps within tile B are only 1.4-1.9 min.

## Confidence

The frozen mean stack is the headline estimator and its verdict is reported as run for every group, with bootstrap errors, control-only amplitudes, median diagnostics and paired medians tabulated per group so that estimator-dependent readings are visible rather than hidden. The primary Sample-A groups does not pass (lag 2) and does not pass (lag 3) the frozen detection rule. The map amplitudes are consistent in scale with the published lag-1 templates and PR1412 brackets for the same target selection where the estimators overlap. Confidence limits are: the elapsed-time bracket (combined tile-A sequence, not a single predecessor exposure); cross-filter Sample A (F158 predecessor to F062 successor, so filter dependence is not separable); Sample B detector/filter confounding; integer-centre rounding under 0.5 px; predecessor peak fluence not measured (saturation flag and psf AB used, as PR920/PR1412); and the frozen latent-level planted verdict FAIL at stack 2.47 (median 0.71, bright supplementary median 1.77), which bounds single-stamp reliability but not the stacked templates, whose noise averages down over the tabulated stamp counts. No per-detector hardware correction is recommended from these data. Lag-1 templates are quoted from the published lag-1 measurement, not re-measured, so lag-L/lag-1 ratios inherit that measurement's estimator and target validity at lag 1.

## Left out

- Same-pointing repeats as a predecessor-successor separation (within-date repeats and same-tile returns, displacements at most about 2.5 px), excluded by design and stated here: a latent there sits under its own star, and PR1412 Sample C is the published displacement-only treatment of that regime. The lag-2/lag-3 successors measured here are separated tile-step repeats (predecessor displacement at least 157 px; lag-1-to-lag-L steps at most about 1 px).
- Lag 1 (not re-stamped; published lag-1 tables are the reference) and lag >= 4 repeats, which exist in the tile-B/successor-tile filter blocks but are out of the frozen scope.
- The F213-last-tile-exposure pair at about 10 min (identified in PR1412 as an open question; the frozen pair list here is PR1412's, unchanged).
- Predecessor peak-pixel fluence (catalogue saturation flag and psf AB used); cross-filter latent colours; sub-pixel template structure below the integer-centre rounding.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A template for the about-10-min F213-last-exposure pair (PR1412 open question) would separate the elapsed-bracket ambiguity in Sample A.
- Lag-4/lag-5 templates on the same tile steps (the tile-B F062 block continues) would extend the bracket series, at diminishing latent level.
- A fluence-normalised version (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the psf-normalised templates here.

## Reproduce

The attached code bundle contains the dated frozen rules (tile-step scope, Samples A and B never pooled, lags never pooled), the pair audit, the target selection from the published lag-1 map target list with lag-L contamination exclusions, the Level-2 range-read stamp extraction with clipped-mean ring sky, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay diagnostics against the published lag-1 tables, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
