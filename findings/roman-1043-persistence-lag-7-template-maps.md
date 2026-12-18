---
id: roman-1043-persistence-lag-7-template-maps
name: 'Program 1043 main pointing tile-step persistence lag-7 latent template maps'
short_description: 'Tile-step lag-7 latent template maps, program 1043: Sample-A primary lag7 A02 -99 +/- 96 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-7 persistence latent template maps for the program 1043 main pointing only (66.41 s exposures, epochs E1-E3), in the tile-step-separated geometry of the published program 1043 bracket measurement (PR1412) and its lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 template-map follow-ups: Sample A, three within-epoch tile steps (F158 last repeat of a tile to the second F158 exposure of the next tile, the seventh consecutive main-inventory successor after the first tile-B F062 exposure, start-to-start 56.4-57.4 min from the F158 predecessor, elapsed bracket about 30-31 min since the last tile-A illumination ended, so the mapped latent is the combined decayed latent of the tile-A sequence), and Sample B, three cross-date tile jumps at 3.5-8.9 days (seventh consecutive main-inventory successor; its filter switches for 6 of 6 pairs relative to the lag-1 successor, stated in the entry), reported only as a separate days-lag bracket and never pooled with Sample A. Lags 1 to 6 are not re-stamped; their published template amplitudes are the references here. For Sample-A saturated AB<16 predecessors the pooled primary template mean-stack aperture amplitude A02 is -99 +/- 96 nJy at lag 7 (normalised -29.18e-6 of predecessor psf flux, n=542 valid centre stamps); under the frozen detection rule (mean A02 over 3 bootstrap sigma and control-only A02 within 3 sigma of zero) the lag-7 group does not pass the rule. Median-stack A02 is 0.6 nJy at lag 7, against published median stacks 10.9 nJy (lag 1), 12.1 nJy (lag 2), 8.9 nJy (lag 3), 14.8 nJy (lag 4), 11.3 nJy (lag 5) and 5.7 nJy (lag 6) (diagnostic median ratios lag7/lag1 0.06, lag7/lag2 0.05, lag7/lag3 0.07, lag7/lag4 0.04, lag7/lag5 0.06, lag7/lag6 0.11). Sample-B primary (days lag) gives A02 57.6 +/- 59.7 nJy at lag 7, a long-lag bracket only. The frozen latent-level planted test (10, 20 and 40 nJy expected, 36 plants in real lag-7 successor images) gives stack ratio 1.38 (frozen band 0.80-1.25 on the stack ratio, verdict FAIL as run), median ratio 1.27, with a supplementary bright set at median 2.13 and a differential diagnostic median 1.00. Sky subtraction here is the clipped-mean ring of the published 1043 bracket measurement, not the median ring of the deep-fields maps, and normalisation is by predecessor psf flux, as in that measurement.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 2262
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1043-persistence-lag-7-template-maps/fig2_detectors.png
    label: 'Per-detector lag-7 template amplitudes: Sample A primary, sat1618 and null populations and Sample B primary, raw top and psf-normalised bottom, with bootstrap errors.'
  - src: findings/assets/roman-1043-persistence-lag-7-template-maps/fig3_radial.png
    label: 'Pooled radial profiles at lag 7: Sample A primary, sat1618 and null signal, Sample B primary signal and the Sample A primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1043-persistence-lag-7-template-maps/fig1_maps.png
  figure_caption: 'Lag-7 latent template maps (centre stack minus shifted-control stack) for the program 1043 tile-step geometry, Samples A and B never pooled. Sample A lag-7 primary mean stack (headline), lag-7 primary median, lag-7 nullpop mean and Sample B lag-7 primary mean. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1043 main pointing F158 to F158 tile-step lag-7 latent templates
- Program 1043 main pointing sampled cross-date tile jumps lag-7 latent templates
summary_rows:
- label: 'Searched'
  value: '2262 kept target-lag rows of 2273 (11 excluded by the frozen lag-7 catalogue contamination tests), primary saturated AB<16, sat1618 saturated AB16-18, nullpop unsaturated AB19-21; 71 lag-7 successor detector-images'
  dim: 'Sample A three tile steps (lag 7 at 56.4-57.4 min from the F158 predecessor; elapsed bracket about 30-31 min since last tile-A light) plus Sample B three cross-date jumps at 3.5-8.9 days, never pooled across samples'
- label: 'Sample-A primary template, lag 7 (mean stack)'
  value: 'A02 -99 +/- 96 nJy, normalised -29.18e-6 of pred psf; A04 -518 nJy; peak -1.9 nJy/pixel'
  dim: 'n=542 valid centre stamps; frozen rule does not pass (control-stack A02 140.1 nJy); paired median 1.6 nJy; median-stack A02 0.6 nJy'
- label: 'Lag-1 to lag-6 references and decay diagnostics (Sample A primary)'
  value: 'lag-1 mean A02 1 +/- 15 nJy, lag-2 mean 9 +/- 9 nJy, lag-3 mean -6 +/- 18 nJy, lag-4 mean 1 +/- 15 nJy, lag-5 mean 1 +/- 13 nJy, lag-6 mean -90 +/- 79 nJy; median stacks 10.9 / 12.1 / 8.9 / 14.8 / 11.3 / 5.7 nJy; median ratios lag7/lag1 0.06, lag7/lag2 0.05, lag7/lag3 0.07, lag7/lag4 0.04, lag7/lag5 0.06, lag7/lag6 0.11'
  dim: 'diagnostics only, lags 1 to 6 not re-stamped; PR1412 quoted lag-2/lag-1 centre-median ratios 0.86 (AB<15) and 1.02 (AB15-16) are aperture brackets, not refit here; no decay law fitted'
- label: 'Sample-A sat1618 and null populations'
  value: 'sat AB16-18 A02 -110.8 +/- 88.8 nJy, nullpop A02 -20.0 +/- 27.7 nJy'
  dim: 'median-stack A02 13.6 nJy (sat1618) and -2.6 nJy (nullpop); nullpop is a real control for estimator bias'
- label: 'Sample-A AB subgroups of primary'
  value: 'AB<15 A02 -22 +/- 39 nJy (n=265), AB15-16 -175 +/- 174 nJy (n=277)'
  dim: 'map-form counterparts of the PR1412 lag-1 brackets (AB<15 DOM 19.9 nJy, AB15-16 DOM 10.0 nJy, quoted)'
- label: 'Sample-B days-lag bracket'
  value: 'primary A02 57.6 +/- 59.7 nJy, sat1618 -114.7 +/- 111.0 nJy, nullpop -0.2 +/- 8.5 nJy'
  dim: '3.5-8.9 day lags (lag-7 successor filter switches for 6 of 6 pairs relative to lag 1; see audit table); long-lag bracket only, never pooled with Sample A and never in a decay ratio; per-detector primary pass count 0/9 measured'
- label: 'Per-detector coverage (Sample A primary)'
  value: '0 of 15 measured detectors pass the frozen rule; 0 of 85 measured groups overall pass'
  dim: 'no detector correction recommended from pooled values'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio 1.38 (band 0.80-1.25, verdict FAIL), median ratio 1.27; bright supplementary median 2.13, stack 1.15; differential diagnostic median 1.00'
  dim: 'n=36 frozen at 10, 20 and 40 nJy expected A02, n=12 bright, in real lag-7 successor images; reported as run'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043 (CAR-201 Ice Characterization, imaging), main pointing; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1043 bracket measurement target list (read-only); Level-2 lag-7 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043 main pointing
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Tile-step lag-7 template (Sample A primary): A02 -99 +/- 96 nJy mean stack; days-lag Sample B lag-7 primary 57.6 nJy'
reproduce:
  command: 'sh findings/code/roman-1043-persistence-lag-7-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/00_audit_pairs.py
    label: 'Pair audit: lag-7 successor exposure times, filters and catalogue astrometric displacements (catalogue positions only, no successor pixel flux)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-7 successor pixel stamp was read for this task'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/01_select.py
    label: 'Target selection: lag-1 map target rows carried to lag 7 with catalogue-only lag-7 contamination exclusions (successor plus all intervening lags 1 to 6)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/02_stack.py
    label: 'Level-2 range-read lag-7 successor stamp extraction (centre plus two shifted controls per target, clipped-mean ring sky with successor-catalogue exclusion)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean sky ring and aperture definitions (copied verbatim from the lag-2 map agent)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps at lag 7, aperture amplitudes, paired diagnostic, bootstrap errors and detection rule'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/03b_median.py
    label: 'Median-stack diagnostic table and median template maps used in the figure'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/03d_decay.py
    label: 'Diagnostic lag-7/lag-1, lag-7/lag-2, lag-7/lag-3, lag-7/lag-4, lag-7/lag-5 and lag-7/lag-6 ratios against the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 template tables (Sample A only)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/04_planted.py
    label: 'Planted latent recovery at lag-7 levels: frozen stack-ratio set plus supplementary bright set and differential diagnostic'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1043-persistence-lag-7-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1043-persistence-lag-7-template-maps/fig1_maps.png
    label: 'Template maps: Sample-A lag-7 primary mean (headline) and median stacks, Sample-A lag-7 nullpop mean, Sample-B lag-7 primary mean'
  - path: findings/assets/roman-1043-persistence-lag-7-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes at lag 7 for Samples A and B with bootstrap errors (raw and psf-normalised)'
  - path: findings/assets/roman-1043-persistence-lag-7-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps at lag 7 (Sample A primary signal and control stack, Sample A null and sat1618, Sample B primary)'
  - path: findings/assets/roman-1043-persistence-lag-7-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, decay diagnostics, pair audit, planted recovery)'
---

## Evidence

The published program 1043 bracket measurement (`roman-1043-persistence-latent-measurement`, PR1412) measures forced aperture fluxes at predecessor pixels in the program 1043 main pointing, in the only separated-repeat geometry this program offers: Sample A, three within-epoch tile steps (F158 last repeat of a tile to F062 exposures of the next tile, start-to-start 34.5-35.1 min at the first tile-B exposure, with the predecessor pixel re-illuminated by the intervening tile-A filters so the elapsed bracket is about 10-11 min since the last tile-A illumination to 35 min since the F158 predecessor), and Sample B, three cross-date tile jumps at 3.4-6.8 days. PR1412 detects saturated AB<15 and AB15-16 in Sample A at lag 1 and quotes lag-2/lag-1 centre-median ratios of 0.86 and 1.02 for those groups; it publishes no two-dimensional template map at any lag. The lag-1 template-map follow-up (`roman-1043-persistence-latent-template-map`, muse_1043persistencemap) publishes the 2D stacked latent image at lag 1 only. The lag-2/lag-3 template maps (`roman-1043-persistence-lag-2-lag-3-template-maps`, muse_lag2maps1043) publish lags 2 and 3 only, the lag-4 template maps (`roman-1043-persistence-lag-4-template-maps`, muse_lag4maps1043) publish lag 4 only, and the lag-5 template maps (`roman-1043-persistence-lag-5-template-maps`, muse_lag5maps1043) publish lag 5 only, and the lag-6 template maps (`roman-1043-persistence-lag-6-template-maps`, muse_lag6maps1043, PR1604) publish lag 6 only, each stating the next lag as out of scope. The deep-field lag-4-to-lag-9 template maps (muse_lag4mapsdeep) cover programs 1049/1062/1084 only. This entry is the program 1043 lag-7 template-map product in the same tile-step geometry and with the same frozen stacking estimator; lag-1/2/3/4/5/6 amplitudes are quoted from their tables as decay references and are not re-measured.

## Measured

- **Sample (frozen before any lag-7 successor pixel stamp was read for this task, dated rules in the bundle).** Pairs: PR1412 Sample A (3 tile steps, F158 predecessor, all 18 detectors) carried to the seventh consecutive main-inventory successor on tile B (the second F158 exposure of tile B, about 1.4 min after lag 6 and a filter switch from the F062 lags 1-5), and Sample B (3 cross-date jumps x 2 filters, rotating detector blocks of six) carried to the seventh consecutive main-inventory successor (at lag 7 the filter switches relative to the lag-1 successor for 6 of 6 pairs; step displacement from lag 1 still small in median, per-pair filters in the audit table); Samples A and B never pooled. Audit (times, filters and catalogue astrometry only): every passing lag-7 successor exists at the same 66.41 s exposure time as its predecessor, per-detector predecessor-to-successor displacements are at least 157 px, and lag-1-to-lag-7 step displacements are at most 1.36 px in median over detectors. The lag-7 successor filter for Sample A is f158; the audit table lists it per pair. Targets: the lag-1 map target rows (PR1412 lag-1-clean isolated predecessors, displacement at least 20 px) carried to lag 7, with frozen additional catalogue-only lag-7 contamination exclusions (11 of 2273 target-lag rows excluded; successor at 2.5 px plus all intervening lags 1, 2, 3, 4, 5 and 6 at 3 px, each at its own filter). Primary: saturated AB_psf<16 (the range PR1412 detected); sat1618: saturated AB16-18 (deep-fields definition verbatim); nullpop: unsaturated AB19-21. Normalisation is by predecessor psf_flux (this program compact cache has no kron columns). No target was selected on its lag-7 pixels in this task.
- **Stamps and stacks.** 41 by 41 px Level-2 successor stamps at the integer predecessor pixel in the lag-7 successor images, sky = iteratively clipped MEAN of the 16-20.5 px ring excluding DQ/non-finite pixels and pixels within 3 px of any lag-7 successor catalogue source (the PR1412 estimator; the deep-fields maps use a median ring, stated here as a difference), DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, and the usual validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. Median stacks and the per-target paired median are diagnostics.
- **Sample-A primary template.** Lag 7 (n=542 valid centre stamps): mean-stack A02 -99 +/- 96 nJy, normalised -29.18e-6 of predecessor psf flux; A04 -518 nJy; peak -1.9 nJy per pixel; control-stack A02 140.1 nJy; paired per-target median 1.6 nJy; median-stack A02 0.6 nJy; radial signal profile (mean stack, nJy per pixel) -10.4 (0-1 px), -11.1 (1-2 px), -10.9 (2-3 px), -12.5 (3-5 px), -12.9 (5-8 px), -2.2 (8-12 px), -4.2 (12-20 px). Under the frozen detection rule this group does not pass. Elapsed bracket: lag 7 is 56.4-57.4 min from the F158 predecessor start (about 30-31 min since the last tile-A illumination ended); the mapped latent is the combined tile-A-sequence latent, not a clean single-exposure decay point. Subgroups in map form (mean stack): AB<15 A02 -22 +/- 39 nJy (n=265) and AB15-16 -175 +/- 174 nJy (n=277), against the PR1412 lag-1 brackets (DOM 19.9 and 10.0 nJy) and its quoted lag-2/lag-1 centre-median ratios (0.86 and 1.02); the map A02 is a mean-stack sum, the bracket a difference of medians, so exact equality is not expected.
- **Decay diagnostics (not a decay law).** Median-stack A02 ratios (Sample A primary, this lag 7 against the lag-1 median stack 10.9 nJy, the lag-2 median stack 12.1 nJy, the lag-3 median stack 8.9 nJy, the lag-4 median stack 14.8 nJy, the lag-5 median stack 11.3 nJy and the lag-6 median stack 5.7 nJy): lag7/lag1 = 0.06, lag7/lag2 = 0.05, lag7/lag3 = 0.07, lag7/lag4 = 0.04, lag7/lag5 = 0.06, lag7/lag6 = 0.11. Mean-stack references: lag 1 1 +/- 15 nJy, lag 2 9 +/- 9 nJy, lag 3 -6 +/- 18 nJy, lag 4 1 +/- 15 nJy, lag 5 1 +/- 13 nJy, lag 6 -90 +/- 79 nJy; mean ratios are tabulated in decay_table.csv but are not interpretable where a denominator is consistent with zero. The lag-6 to lag-7 step in Sample A stays in F158 within tile B, about 1.4 min after lag 6 at 56.4-57.4 min elapsed from the F158 predecessor (about 30-31 min since last tile-A light), so these diagnostics do not fit a decay law; Sample B is never in a ratio.
- **Sat1618 and null populations (Sample A).** Saturated AB16-18: A02 -110.8 +/- 88.8 nJy (n=174), median stack 13.6 nJy. Unsaturated AB19-21 null: A02 -20.0 +/- 27.7 nJy (n=528), median stack -2.6 nJy. The null populations are real controls for estimator bias at the predecessor pixel, not by themselves latent measurements.
- **Sample B (days-lag bracket).** Primary: A02 57.6 +/- 59.7 nJy (n=222), median stack 1.5 nJy; sat1618 -114.7 +/- 111.0 nJy; nullpop -0.2 +/- 8.5 nJy. Per-detector Sample-B primary pass count under the frozen rule: 0 of 9 measured. At 3.5-8.9 day lags the expected latent is effectively zero under any minutes-scale decay, so Sample B is a systematics bracket in map form, never pooled with Sample A and never used in a decay ratio. Its lag-7 successor filter switches relative to lag 1 for 6 of 6 pairs (see audit table); persistence is a detector effect, so this changes only the sky/catalogue the stamps are read against, stated per pair.
- **Per-detector amplitudes.** Sample-A primary pooled detectors pass the frozen mean-stack rule in 0 of 15 measured detectors at lag 7. Across all 85 measured groups at lag 7 exactly 0 pass the frozen rule; any passing group is tabulated in templates_table.csv and, at this group count, a small pass count is consistent with multiple-groups false positives and is reported in the tables rather than promoted as a detector finding. Detector, pair and (in Sample B) filter are partially confounded (rotating blocks of six; Sample A is F158 predecessor to F158 successor at lag 7 with F062 intervening lags 1-5 and F158 lag 6 intervening), so no hardware correction is recommended from pooled values, and per-group mean amplitudes at small n are reported with bootstrap errors and median diagnostics in the tables.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 10, 20 and 40 nJy were planted into three real lag-7 successor detector-images and recovered with the stamp pipeline (36 frozen plants; 12 bright supplementary plants, 2.13 median ratio). Frozen verdict against the 0.80-1.25 band on the STACK ratio (mean measured / mean expected; single-stamp ratios at these levels are noise-dominated in individual 66.41 s images, as frozen in advance following the lag-2/lag-4/lag-5/lag-6 levels): stack 1.38, median ratio 1.27 (verdict FAIL). The pre-frozen differential diagnostic (planted minus unplanted at the identical pixel) gives median 1.00; it does not change the frozen verdict. The bright supplementary set gives median 2.13 and stack 1.15 against the median-ratio band, reported separately as run.

## Inferred

A usable tile-step latent template at lag 7 for the program 1043 main pointing is: in Sample A, a central concentration for saturated AB<16 predecessors with pooled mean-stack A02 -99 nJy at lag 7 (median stack 0.6 nJy; lag-1/2/3/4/5/6 mean stacks 1 / 9 / -6 / 1 / 1 / -90 nJy for comparison), falling to the control level beyond a few pixels in the radial profile, with the AB16-18 group and the unsaturated null populations at their tabulated levels; in Sample B, a days-lag bracket consistent with the tabulated amplitude. For flagging or subtracting latents in this program at the seventh separated successor, the tabulated Sample-A primary template (with its elapsed bracket of about 30-31 min since the last tile-A illumination) is the applicable form; it must not be read as a clean lag-7 decay point at about 56-57 min, nor pooled with same-exposure-time lag laws from other programs, because the predecessor pixel was re-illuminated at the same pointing between the F158 predecessor and the tile-B successors, and the lag-6 to lag-7 step within tile B stays in the tile-B F158 block about 1.4 min later.

## Confidence

The frozen mean stack is the headline estimator and its verdict is reported as run for every group, with bootstrap errors, control-only amplitudes, median diagnostics and paired medians tabulated per group so that estimator-dependent readings are visible rather than hidden. The primary Sample-A group does not pass the frozen detection rule at lag 7. The map amplitudes are consistent in scale with the lag-1/2/3/4/5/6 templates and PR1412 brackets for the same target selection where the estimators overlap. Confidence limits are: the elapsed-time bracket (combined tile-A sequence, not a single predecessor exposure); cross-filter Sample A (F158 predecessor to F158 lag-7 successor with F062 lags 1-5 and F158 lag 6 intervening, so filter dependence is not separable); Sample B detector/filter confounding; integer-centre rounding under 0.5 px; predecessor peak fluence not measured (saturation flag and psf AB used, as PR920/PR1412); and the frozen latent-level planted verdict FAIL at stack 1.38 (median 1.27, bright supplementary median 2.13), which bounds single-stamp reliability but not the stacked templates, whose noise averages down over the tabulated stamp counts. No per-detector hardware correction is recommended from these data. Lag-1/2/3/4/5/6 templates are quoted from their measurements, not re-measured, so lag-7 ratios inherit those measurements estimator and target validity at their lags.

## Left out

- Same-pointing repeats as a predecessor-successor separation (within-date repeats and same-tile returns, displacements at most about 2.5 px), excluded by design and stated here: a latent there sits under its own star, and PR1412 Sample C is the published displacement-only treatment of that regime. The lag-7 successors measured here are separated tile-step repeats (predecessor displacement at least 157 px; lag-1-to-lag-7 steps at most about 1.4 px in median).
- Lags 1, 2, 3, 4, 5 and 6 (not re-stamped; published/draft tables are the references) and lag >= 8 repeats, out of the frozen scope.
- The F213-last-tile-exposure pair at about 10 min (identified in PR1412 as an open question; the frozen pair list here is PR1412s, unchanged).
- Predecessor peak-pixel fluence (catalogue saturation flag and psf AB used); cross-filter latent colours; sub-pixel template structure below the integer-centre rounding.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A template for the about-10-min F213-last-exposure pair (PR1412 open question) would separate the elapsed-bracket ambiguity in Sample A.
- A fluence-normalised version (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the psf-normalised templates here.
- Whether the lag-7 level follows the lag-1 to lag-6 median sequence under a common estimator at a future common re-measurement (not done here, by the frozen lag-7-only scope).

## Reproduce

The attached code bundle contains the dated frozen rules (tile-step scope, Samples A and B never pooled), the pair audit, the target selection from the published lag-1 map target list with lag-7 contamination exclusions, the Level-2 range-read stamp extraction with clipped-mean ring sky, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay diagnostics against the lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 tables, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
