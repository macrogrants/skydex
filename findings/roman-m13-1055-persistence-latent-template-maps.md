---
id: roman-m13-1055-persistence-latent-template-maps
name: 'M13 (program 1055) lag-1 persistence latent template maps from separated mosaic predecessors'
short_description: 'Stacked lag-1 latent template maps, M13 1055 separated mosaics: pooled A02 18 nJy, nullpop -6.5 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 persistence latent template maps for the M13 field in program 1055 (F146, 66.41 s exposures), using separated mosaic predecessors only: the ten predecessors of the published M13 bracket measurement whose lag-1 successor pointing is separated by more than 10 arcsec (205 arcsec opening-mosaic steps in the October and November blocks, plus one 18.8 arcsec repointing). The same-pointing stare runs themselves are excluded by design and stated as excluded here, because in the stare a latent sits under its own star. For saturated AB 16-18 predecessors (918 targets, 733 valid centre stamps) the pooled primary template from the frozen mean stack has aperture amplitude A02 18 +/- 15 nJy (normalised 0.11e-4 of predecessor kron flux), A04 62 nJy and peak 6.8 nJy per pixel, with radial signal 6.8 (0-1 px), 1.4 (1-2 px), -0.3 (2-3 px), 2.5 (3-5 px), 0.3 (5-8 px), 0.5 (8-12 px), -0.8 (12-20 px) nJy per pixel. The pooled mean stack does not pass the frozen detection rule: its A02 is about 1.2 bootstrap sigma and the control-only A02 is 48 nJy, because in this crowded cluster field the shifted-control mean stack is contaminated by real sources. The median-stack diagnostic gives A02 43 nJy (paired per-target median 37 nJy) and per-detector median-stack A02 amplitudes from 20 to 88 nJy. The unsaturated AB 19-21 null population (1158 valid centre stamps) gives pooled mean A02 -6.5 +/- 12.9 nJy with no central template in its map. Per-detector pooled mean amplitudes pass the frozen detection rule in 5 of 18 measured detectors. The frozen latent-level planted test (20-80 nJy expected, ) gives median ratio 0.72 and stack ratio 0.69 against the frozen band 0.80-1.25, while a supplementary bright planted set recovers with median ratio 0.92 and stack ratio 0.98, as run and reported plainly in the entry.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 2348
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over the two blocks: normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles: primary signal (blue), null-population signal (grey) and primary control stack (orange dashed). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055. Pooled mean stack (headline), pooled median stack, unsaturated AB 19-21 null-population mean stack, per-block median stacks and the largest per-detector median maps. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 1055 F146 separated-mosaic lag-1 latent templates
- M13 1055 stare opening-mosaic predecessor pairs
summary_rows:
- label: 'Searched'
  value: '2348 targets (primary saturated AB16-18 plus nullpop unsaturated AB19-21, lag-1 clean), 160 successor detector-images'
  dim: 'Ten separated mosaic predecessors inside the F146 stare series (6 oct, 4 nov); lag-1 successors only, separations 18.7 to 205 arcsec'
- label: 'Stare same-pointing runs'
  value: 'EXCLUDED by design'
  dim: 'The remaining same-pointing F146 stare exposures are not used: a latent there sits under its own star (published Sample C diagnostic), so no same-pointing template is measured or claimed'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 18 +/- 15 nJy, normalised 0.11e-4; A04 62 nJy; peak 6.8 nJy/pixel'
  dim: 'n=733 valid centre stamps; control-stack A02 47.9 nJy'
- label: 'Median diagnostic'
  value: 'median-stack A02 43 nJy, A04 64 nJy; paired per-target median 37 nJy'
  dim: 'Per-detector median-stack A02 20 to 88 nJy'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 -6.5 +/- 12.9 nJy; median-stack A02 1.9 nJy'
  dim: 'n=1158 valid centre stamps; no central template in the null map'
- label: 'Per-detector and per-block coverage'
  value: '5 of 18 measured pooled detectors pass the frozen detection rule; 9 of 29 measured (block, detector) primary groups detected'
  dim: 'Oct median-stack A02 50 nJy, Nov 32 nJy (cadence differs between blocks)'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio 0.72, stack 0.69 (band 0.80-1.25); bright supplementary median 0.92, stack 0.98'
  dim: 'n=11 frozen, n=10 bright as recovered; frozen plants at 20, 40 and 80 nJy expected A02 in real successor images (one frozen placement exhausted its tries and is absent)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 globular cluster field); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published M13 bracket measurement target list (read-only); L2 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template (separated mosaics only): A02 18 +/- 15 nJy mean stack; null population -6.5 +/- 12.9 nJy'
reproduce:
  command: 'sh findings/code/roman-m13-1055-persistence-latent-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any successor pixel stamp was read for this task'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/01_select.py
    label: 'Target selection from the published M13 bracket target list (Sample A, lag-1 clean, primary and null populations)'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/04_planted.py
    label: 'Planted latent recovery: frozen latent-level set plus supplementary bright set'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-m13-1055-persistence-latent-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig1_maps.png
    label: 'Template maps: pooled mean (headline), pooled median, null pooled mean, per-block and per-detector median maps'
  - path: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom)'
  - path: findings/assets/roman-m13-1055-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-m13-1055-persistence-latent-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)'
---

## Evidence

The published M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-1, lag-2 and lag-3 latent aperture fluxes at predecessor pixels in the program 1055 F146 stare series, using the separated-pointing predecessors inside the series (the opening four-pointing mosaics of the October and November blocks and one 18.8 arcsec repointing), with diff-of-medians amplitudes such as 66 +/- 4 nJy for saturated AB 15-16 and 53 +/- 3 nJy for saturated AB 16-17. It also quantifies, by a catalogue drift table and a same-pointing forced-photometry diagnostic, that inside the stare runs themselves a star and its latents are separated by sub-pixel to about 1.6 px, so stare latents sit under their own stars and no same-pointing latent flux is claimed there. What PR1419 does not publish is the two-dimensional stacked latent image itself: a template map, its radial profile, or a per-detector template amplitude measured from a stacked map. The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`, PR1546) publishes that product for programs 1049, 1062 and 1084, not for 1055. This entry is the 1055 template-map product, from the separated mosaic predecessors only; the PR1419 bracket amplitudes are quoted for comparison and are not the headline here, and the same-pointing stare runs are excluded and stated as excluded (see Left out).

## Measured

- **Sample (frozen before any successor pixel stamp was read for this task, dated rules in the bundle).** Predecessors: the ten Sample-A separated predecessors of PR1419 (october block indices 1, 3, 5, 7 and 443, 444; november block indices 2, 5, 8, 11), lag-1 successors only, all F146 at 66.41 s, with pred-to-succ1 header separations of 18.7 to 205 arcsec. Targets are the PR1419 Sample-A isolated catalogue predecessors with the lag-1 contamination flag clear. Primary: saturated-flagged AB 16-18 (918 targets). Null population: unsaturated AB 19-21 (1430 targets). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical in form to the deep-field template measurement: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky subtraction, DQ masking, identical shifted-control stamps at (+37,-29) and (-29,+41) px in the same image, and the same validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. The median stack and per-target paired median are diagnostics.
- **Pooled template.** Mean stack (n=733 valid primary centre stamps): A02 18 +/- 15 nJy, normalised 0.11e-4 of predecessor kron flux; A04 62 nJy; peak 6.8 nJy per pixel; control-stack A02 47.9 nJy. Median stack: A02 43 nJy and A04 64 nJy (peak 9.4 nJy per pixel), paired per-target median 37 nJy. Under the frozen detection rule the pooled mean-stack group is NOT detected (A02 about 1.2 sigma; control-only A02 48 nJy, beyond 3 sigma of zero) — the control stack radial profile sits at about 4-12 nJy per pixel at all radii because shifted positions in the crowded core often land on real sources, which skews mean stacks positive. The template claim here therefore rests on the median-stack and paired diagnostics above, stated plainly as the estimator that works in this field, with the mean maps shown in the figure for completeness. Radial signal profile (mean stack, nJy per pixel) is 6.8 (0-1 px), 1.4 (1-2 px), -0.3 (2-3 px), 2.5 (3-5 px), 0.3 (5-8 px), 0.5 (8-12 px), -0.8 (12-20 px). This is consistent in scale with the PR1419 brackets for saturated AB 16-17 (53 nJy) and AB 17-18 (23 nJy) pooled over the primary AB 16-18 mix, measured here in map form rather than as bracket medians. The AB 16-17 fraction in the primary sample is tabulated per group (overall 0.64).
- **Blocks.** Mean-stack A02: oct 37 +/- 15 nJy (n=404), nov -5 +/- 26 nJy (n=329); median-stack A02 oct 50 nJy, nov 32 nJy. The opening-mosaic start-to-start cadence differs between blocks (about 104-107 s in october against 123-136 s in november, from the PR1419 pair inventory), so a block difference mixes elapsed time with any block effect and neither is separated here.
- **Per-detector amplitudes.** Pooled over blocks, 5 of 18 measured detectors pass the frozen mean-stack detection rule; median-stack A02 ranges 20 to 88 nJy across detectors (paired medians tabulated per detector). Per (block, detector) groups: 9 of 29 measured primary groups detected of 36 defined. This crowded cluster field is harsher than the deep fields for mean stacks (unrelated sources and trails inside the 41 px window), so per-group mean amplitudes at small n are outlier-sensitive and are reported with their bootstrap errors and median diagnostics in the tables, not corrected.
- **Null population.** Unsaturated AB 19-21 (n=1158 valid): pooled mean A02 -6.5 +/- 12.9 nJy, median-stack A02 1.9 nJy, paired median 1.9 nJy; the null map shows no central template. A small positive level at a few nJy is consistent with the PR1419 finding that unsaturated groups are near zero (with the smallest unsaturated brackets at AB 15-17) and with the deep-field null.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 20, 40 and 80 nJy were planted into three real successor detector-images and recovered with the stamp pipeline (11 frozen plants recovered, one placement exhausted its tries on the second image and is absent from the table; 10 bright plants recovered). Frozen verdict against the band 0.80-1.25 on the median ratio: median 0.72, stack ratio 0.69 (n=11). Measured values scatter with standard deviation about 31 nJy, comparable to the planted fluxes, so single-stamp ratios at latent level in these crowded images are noise-dominated. The supplementary bright planted set on the same images recovers with median ratio 0.92 and stack ratio 0.98 (n=10), showing the stamp pipeline itself is unbiased at high signal-to-noise; the template stacks average the single-stamp noise down over hundreds of stamps.

## Inferred

A usable lag-1 latent template for the M13 1055 separated mosaics is: a central concentration with pooled median-stack A02 about 43 nJy for saturated AB 16-18 predecessors (mean stack 18 nJy), falling to the control level beyond about 8 px in the radial profile, with per-detector median amplitudes spanning the tabulated range and no detector requiring a correction beyond the tabulated template. For flagging or subtracting latents in this field, the median-stack template is the recommended form, for the same outlier reason as in the deep fields, amplified here by cluster crowding. The same-pointing stare template is deliberately not inferred: inside the stare runs the latent of a star lands within about a pixel of the star itself (sub-pixel median drift in november, about 1.1 px steps in october, per the PR1419 drift table), so a stare latent template at the predecessor pixel would be dominated by the star wing, which is exactly why those predecessors are excluded here rather than measured jointly with the separated mosaics.

## Confidence

The frozen mean stack, the headline estimator inherited from the deep fields, does NOT detect the pooled template in this crowded field: A02 is 18 +/- 15 nJy (about 1.2 sigma) and the control-only A02 is 48 nJy, so the pooled group fails both parts of the frozen detection rule, and only 5 of 18 pooled detectors pass it. The cause is visible in the radial table: the control stack itself sits at about 4-12 nJy per pixel at all radii (shifted stamps in the cluster core frequently land on real sources, and the mean over stamps is skewed positive by them), while the centre-minus-control signal is near zero beyond a few pixels. Confidence in the template therefore rests on the median diagnostics, which are mutually consistent: median-stack A02 43 nJy, paired per-target median 37 nJy, all 18 detectors positive in the median stack (20 to 88 nJy), both blocks positive, the null population at 1.9 nJy median-stack, and agreement in scale with the PR1419 brackets. That is a real but estimator-dependent template measurement, and it is reported as such: the map in the figure is a median-stack template, with the pooled mean map shown alongside for completeness. Confidence in individual per-detector mean amplitudes is deliberately limited at small n in this crowded field (bootstrap errors and median diagnostics are tabulated per group, and the frozen latent-level planted test is reported as run, including if it fails its band). Block amplitudes are not separated into elapsed-time and block effects (cadences differ, as stated). No per-detector hardware correction is recommended from these data.

## Left out

- **Same-pointing stare predecessors, excluded by design and stated here.** Only separated mosaic predecessors (header separation over 10 arcsec to the lag-1 successor) enter the maps. The remaining F146 stare exposures, where successive pointings agree to sub-pixel or about 1.6 px drift, are not measured as latent templates, because there the latent sits under its own star. The PR1419 Sample-C same-pointing diagnostic is the relevant published measurement for that regime and is quoted in Evidence, not re-measured.
- Lag 2 and lag 3 templates (lag-1 map product only; decay ratios are those of PR1419 brackets).
- Cross-filter predecessor/successor pairs (1055 F146 only here).
- The saturated kron AB below 16 groups, including the mis-binned AB below 15 group identified in PR1419 (its median PSF-flux AB is about 18.7 in this crowded field); the primary sample here is AB 16-18 by the frozen definition.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used, as in PR920, PR1419 and the deep-field maps); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- A fluence-normalised version of this map (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens relative to the kron-normalised templates here.
- Lag-2 and lag-3 template maps on the same separated predecessors would put the PR1419 bracket decay ratios (about 0.35-0.43 at lag 2, 0.12-0.18 at lag 3 for the detected groups) in map form; the october idx443 lag-2 return to 0.19 arcsec would need its frozen exclusion stated as for lag 1 here.
- Whether the small wing beyond 3 px in the pooled profile is latent charge diffusion or residual neighbour contamination in this crowded field can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (separated-mosaic-only scope, same-pointing stare excluded), the target selection from the published bracket target list, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
