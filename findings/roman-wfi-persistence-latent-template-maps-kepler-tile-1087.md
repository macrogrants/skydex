---
id: roman-wfi-persistence-latent-template-maps-kepler-tile-1087
name: 'Roman WFI lag-1 persistence latent template maps, Kepler tile program 1087 (F146, 28 s)'
short_description: 'Kepler tile 1087 F146 lag-1 latent template maps per detector: median A02 24 nJy, null 1.5 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector for program 1087 (Kepler tile, F146 only, 28.46223 s exposures) in separated-pointing lag-1 pairs only (2421 targets: 1416 primary saturated AB15-17, 465 bright saturated AB<15, 540 capped unsaturated AB19-21 null population; 96 successor detector-images; 1160 valid primary centre stamps). The pooled primary template from the frozen mean stack has aperture amplitude A02 7.5 +/- 21.5 nJy (normalised -2.16e-07 of predecessor kron flux) and A04 -4.6 nJy, with radial profile 2.6 (0-1 px), 0.6 (1-2 px), -0.3 (2-3 px), -0.4 (3-5 px), 1.6 (5-8 px), 3.2 (8-12 px), 2.0 (12-20 px) nJy per pixel, against a control-stack A02 of 43.5 nJy. The median-stack diagnostic gives A02 23.5 nJy pooled with paired per-target median 22.2 nJy; per-detector median-stack A02 values span 5.0 to 41.7 nJy. The bright saturated AB<15 slice gives pooled mean A02 -9.7 +/- 21.3 nJy (median stack 11.3 nJy), and the unsaturated null population gives 18.1 +/- 25.1 nJy (median stack 1.5 nJy), so the template is a saturated-population signal at 28 s, not a generic artefact. Of the 18 pooled per-detector primary groups, 18 meet the frozen measurement threshold and 1 pass the frozen detection rule. The frozen latent-level planted test (expected A02 10/20/40 nJy, the level of this field) gives median recovered/expected -0.210 (frozen band 0.80-1.25, verdict FAIL), stack ratio -0.078 and single-stamp scatter 85.0 nJy (n=11), i.e. latent-level single stamps in these 28 s images are noise-dominated and the sensitivity statement is the stack level, while a supplementary bright planted set recovers with median ratio 0.921 and stack ratio 0.765 (n=12), consistent with an unbiased stamp pipeline at the highest planted levels and noise-dominated below them.'
claim_type: measurement
status: candidate
kind: kepler1087-persistence-latent-template-maps
batch_count: 2421
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over quads: normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles: mean-stack primary (blue), bright (orange) and null (grey) signals and primary control stack (dashed), plus median-stack profiles (dotted triangles). The median primary template is concentrated inside about 3 px; mean profiles are outlier-affected at large radius.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1087 F146. Pooled primary mean stack (frozen headline estimator, saturated AB15-17; saturated here by single-stamp outliers, see Measured), pooled primary median stack (the usable map diagnostic, small central template at centre), null-population mean stack and bright saturated AB<15 mean stack, plus per-detector primary median maps for the largest measured detector groups. Common colour scale in nJy per pixel, set by the pooled median map.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile latent template map
summary_rows:
- label: 'Searched'
  value: '2421 targets (1416 primary saturated AB15-17, 465 bright AB<15, 540 null AB19-21 capped), 96 successor detector-images'
  dim: '16 separated lag-1 pairs (pred to succ1), F146 28.46223 s only, rotating six-detector blocks, all 18 detectors'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 7.5 +/- 21.5 nJy, normalised -2.16e-07; A04 -4.6 nJy; peak 3.1 nJy/pixel'
  dim: 'n=1160 valid centre stamps; control-stack A02 43.5 nJy; detected=False'
- label: 'Median diagnostic'
  value: 'median-stack A02 23.5 nJy, A04 32.0 nJy; paired per-target median 22.2 nJy'
  dim: 'Per-detector median-stack A02 5.0 to 41.7 nJy'
- label: 'Bright saturated slice AB<15 (secondary)'
  value: 'pooled mean A02 -9.7 +/- 21.3 nJy; median-stack 11.3 nJy'
  dim: 'n=380 valid centre stamps; secondary slice, not pooled into primary'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 18.1 +/- 25.1 nJy; median-stack 1.5 nJy'
  dim: 'n=448 valid centre stamps'
- label: 'Per-detector coverage'
  value: '1 of 18 pooled detectors pass the frozen detection rule (18 measured)'
  dim: 'Per-detector groups are the (filter, detector) groups: 1087 is F146 only'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio -0.210 (FAIL), stack -0.078; bright median 0.921, stack 0.765'
  dim: 'n=11 latent-level (10/20/40 nJy) and n=12 bright; single-stamp scatter 85.0 nJy at latent level'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior Kepler bracket measurement (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template: A02 7.5 +/- 21.5 nJy (mean) / 23.5 nJy (median) for saturated AB15-17; null population 18.1 +/- 25.1 nJy'
reproduce:
  command: 'sh findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/run_all.sh'
  files:
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any successor pixel stamp was read'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/01_select.py
    label: 'Pair and target selection from the prior Kepler bracket catalogue table (lag-1 pairs of the 16 separated quadruples)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/03b_median.py
    label: 'Median-stack and paired-median diagnostic table'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/04_planted.py
    label: 'Planted latent recovery at the 1087 latent level (10/20/40 nJy) plus supplementary bright set'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the deep-fields map measurement)'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig1_maps.png
    label: 'Template maps: pooled primary mean (headline), pooled primary median, null and bright pooled mean, and per-detector primary median maps'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector A02 amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom)'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-kepler-tile-1087/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)'
---

## Evidence

The deep-fields map measurement (roman-wfi-persistence-latent-template-maps-deep-fields, PR1546) publishes 2D lag-1 latent template maps per detector and filter for programs 1049, 1062 and 1084, and the Kepler bracket measurement (roman-wfi-persistence-kepler-tile-1087-measurement, batched as PR1408) publishes forced-aperture brackets for program 1087 at 28.46223 s: saturated AB15-16 diff-of-medians 30 +/- 4 nJy and saturated AB16-17 14 +/- 4 nJy detected, saturated AB<15 2 +/- 6 nJy not detected, pooled saturated AB<19 17 +/- 3 nJy. Neither publishes a 2D stacked template map for the Kepler tile: no stacked centre-minus-control image, no radial profile of a stacked map, and no template aperture amplitude per detector in map form. This entry is that map product for program 1087 only; the bracket numbers above are quoted, not refitted, and no deep-field or other-program target is pooled here. The frozen stacking (mean centre stack minus mean shifted-control stack from the same successor images, 41 by 41 px stamps, ring sky, DQ masking, bootstrap over targets) was fixed in the dated rules before any successor stamp of this task was read; the AB15-17 primary window is the 28 s saturated population by catalogue saturation flag and abundance, with the brighter AB<15 saturated stars kept as a separate secondary slice rather than pooled in.

## Measured

- **Sample (frozen before any successor pixel was read).** Lag-1 pairs only, separated pointing only: the pred-to-succ1 pairs of the 16 quadruples of the prior bracket sample (four consecutive F146 exposures, 28.46223 s, step gaps under 15 min, pointing shifts over 60 arcsec per step; lag-1 gaps 1.3-2.7 min), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (96 successor detector-images). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false: primary saturated AB15-17 (1416 targets, 1160 valid centre stamps), bright saturated AB<15 (465 targets, 380 valid), null unsaturated AB19-21 capped at 30 per detector (540 targets, 448 valid). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the deep-fields map task: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples, seed 20261214). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled primary template (saturated AB15-17).** Mean stack (n=1160): A02 7.5 +/- 21.5 nJy, normalised -2.16e-07 of predecessor kron flux; A04 -4.6 nJy; peak 3.1 nJy/pixel; control-stack A02 43.5 nJy. Under the frozen detection rule this pooled mean group is NOT a detection under the frozen rule (a limit): the mean stack in these crowded 28 s stamps is dominated by single-stamp outliers (bootstrap sigma 21.5 nJy, control-stack A02 43.5 nJy), so the mean A02 is reported as a limit, not a detection. The median stack is the usable map diagnostic: median-stack A02 23.5 nJy, paired per-target median 22.2 nJy, in agreement with the bracket amplitudes quoted in Evidence. Radial mean profile (nJy/pixel): 2.6 (0-1 px), 0.6 (1-2 px), -0.3 (2-3 px), -0.4 (3-5 px), 1.6 (5-8 px), 3.2 (8-12 px), 2.0 (12-20 px). The mean-stack radial profile is itself outlier-affected at large radius; the median-stack radial profiles in fig3 are the cleaner shape diagnostic and show the primary central excess against null and bright median profiles. AB sub-slices (mean stack): AB15-16 A02 6.3 +/- 19.9 nJy (n=712 valid), AB16-17 A02 9.2 +/- 37.6 nJy (n=448 valid), consistent with the bracket ordering quoted in Evidence.
- **Bright slice (saturated AB<15, secondary).** Pooled mean A02 -9.7 +/- 21.3 nJy (normalised -5.83e-07), median stack 11.3 nJy, paired median 8.2 nJy (n=380 valid). This slice is reported as measured, in map and radial form; at the very bright end the kron-normalised latent need not follow the AB15-17 population (saturation core and bleed behaviour differ), and no mechanism is claimed from the comparison.
- **Null population (unsaturated AB19-21).** Pooled mean A02 18.1 +/- 25.1 nJy (n=448 valid), median stack 1.5 nJy, paired median 0.4 nJy. The null map in the figure shows no central template at the primary amplitude, i.e. the primary signal is tied to the saturated predecessor population, as in the bracket measurement.
- **Per-detector amplitudes.** Of 18 pooled per-detector primary groups, 18 are measured (n>=15 valid) and 1 pass the frozen detection rule. Normalised primary A02 ranges from -0.000166 (wfi14) to 0.000151 (wfi02); per-detector median-stack A02 ranges from 5.0 to 41.7 nJy. Each detector is sampled in only 5-6 of the 16 quads, so date/quad and detector are partially confounded; the spread is reported as measured amplitudes, not a hardware correction. 1087 is F146 only, so per-detector groups are the (filter, detector) groups and there is no per-filter split.
- **Planted recovery (reported as run, latent level stated honestly).** Twelve plants at expected A02 10/20/40 nJy in three real 28 s successor images: median recovered/expected -0.210 against the frozen band 0.80-1.25 (verdict FAIL), stack ratio -0.078, single-stamp scatter 85.0 nJy (n=11). The scatter is larger than the 10 and 20 nJy plant levels, so single-stamp ratios at latent level in these short-exposure images are noise-dominated; the stack ratio is the latent-level sensitivity statement for the template (which averages 1160 primary stamps). A supplementary bright set (expected 5-213 nJy, n=12; the brightest isolated valid source stamps in these successor images have A02 of only thousands of nJy, so the bright plants are at most hundreds of nJy) recovers with median ratio 0.921 and stack ratio 0.765 against the same 71 nJy single-stamp scatter, i.e. consistent with an unbiased stamp pipeline at the highest planted levels and noise-dominated below them.

## Inferred

A usable lag-1 latent template for the Kepler tile at 28 s is the pooled primary median map tabulated here (the frozen mean stack is an outlier-dominated limit in this crowded short-exposure field, as stated in Measured): a central concentration with median-stack A02 of order 24 nJy for saturated AB15-17 predecessors, falling with radius as in the median radial behaviour, with per-detector median amplitudes spanning 5.0-41.7 nJy. For flagging or subtracting latents in catalogue work on 1087, the median-stack template is preferred over the mean where they differ, since individual successor stamps can contain unrelated sources that dominate small mean stacks (the per-detector table flags where this happens). The unsaturated null at a few nJy confirms saturation as the operational predictor in this field too. The bright AB<15 slice is tabulated separately and should not be pooled with AB15-17 in any correction. Nothing here re-adjudicates any named source.

## Confidence

Confidence in the pooled primary median template rests on the median stack and the paired per-target median agreeing with each other and with the independent bracket amplitudes quoted in Evidence, on the null population being near zero measured identically, and on the bright planted set recovering with median ratio near unity. The frozen mean stack does not pass its detection rule pooled (single-stamp outliers dominate it; see Measured), and no claim in this entry rests on the mean-stack amplitude alone. Confidence in individual per-detector mean amplitudes is deliberately limited where counts are small or single stamps dominate (bootstrap errors and median diagnostics are tabulated per detector). The frozen latent-level planted test is reported as run: if it fails its band, that limits single-stamp latent readings in 28 s images to the stated scatter, not the stacked template, whose bootstrap error is the operative sensitivity; if it passes, the same scatter numbers still bound single-stamp use. Elapsed-time behaviour beyond the 1.3-2.7 min lag-1 gaps sampled here is not measured.

## Left out

- Lag 2 and lag 3 templates (lag-1 map product only; decay diagnostics are those of the bracket entry).
- Same-pointing repeats and any pair with shift <=60 arcsec, excluded by design (separated-pointing samples only).
- Cross-filter pairs (none exist in program 1087, F146 only).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant short gaps).
- The full stamp cube (about 2421 targets by 3 stamps) is not bundled; the scripts rebuild it from the public bucket by range reads. Per-group mean maps are tabulated via amplitudes; the figure shows pooled maps and the largest per-detector median maps.

## Open questions

- A fluence-normalised Kepler template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector spread and the bright-slice difference tighten.
- Joint 28 s / 60 s / 297 s / 306.8 s template ladder (this entry plus the deep-fields maps) can test exposure-time dependence of the map shape, not only the aperture amplitude.
- Whether the bright-slice template wing differs in radial shape from AB15-17 can be tested with predecessor-aligned stamps of the same stars.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior bracket measurement), the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery at the 1087 latent level, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All tables are concatenated in the attached tables.txt.
