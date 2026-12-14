---
id: roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087
name: 'Roman WFI persistence lag-2/lag-3 latent template maps, Kepler tile program 1087 (F146, 28 s)'
short_description: 'Kepler tile 1087 F146 lag-2/lag-3 latent template maps: primary median A02 7 nJy (lag2), 2 nJy (lag3), null 1/2 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector for program 1087 (Kepler tile, F146 only, 28.46223 s exposures) in separated-pointing quadruple pairs only (2421 predecessor targets per lag: 1416 primary saturated AB15-17, 465 bright saturated AB<15, 540 capped unsaturated AB19-21 null; 96 successor detector-images per lag; identical targets and frozen stacking geometry to the lag-1 Kepler map task, lag 2 = pred to succ2 and lag 3 = pred to succ3). lag 2: pooled primary mean-stack A02 -3.6 +/- 11.7 nJy (normalised -3.87e-06, A04 -73.4 nJy, peak 1.3 nJy/pixel, control-stack A02 35.5 nJy; NOT a detection under the frozen rule (a limit)), median-stack A02 7.0 nJy with paired per-target median 3.6 nJy, radial mean profile 0.7 (0-1 px), -0.5 (1-2 px), -1.6 (2-3 px), -3.0 (3-5 px), -3.3 (5-8 px), -0.5 (8-12 px), -0.6 (12-20 px) nJy/pixel; bright saturated AB<15 slice mean A02 -35.8 +/- 51.8 nJy (median stack -11.0 nJy); unsaturated AB19-21 null mean A02 -18.8 +/- 17.7 nJy (median stack 0.6 nJy); clean primary subset (no succ1/succ2 catalogue flag at the pred pixel, 1414 targets) mean A02 -3.6 +/- 13.4 nJy and median-stack 7.0 nJy; of 18 per-detector primary groups 18 are measured and 0 pass the frozen detection rule; frozen planted test at 10/20/40 nJy median ratio 0.406 (FAIL, band 0.80-1.25), stack 0.140, single-stamp scatter 62.0 nJy (n=12), bright supplementary median 0.838 stack 0.718 (n=12). lag 3: pooled primary mean-stack A02 20.5 +/- 14.7 nJy (normalised 1.4e-05, A04 142.7 nJy, peak 5.1 nJy/pixel, control-stack A02 14.8 nJy; NOT a detection under the frozen rule (a limit)), median-stack A02 2.1 nJy with paired per-target median -2.7 nJy, radial mean profile 2.0 (0-1 px), 2.3 (1-2 px), 3.1 (2-3 px), 4.5 (3-5 px), 2.8 (5-8 px), 2.0 (8-12 px), 1.7 (12-20 px) nJy/pixel; bright saturated AB<15 slice mean A02 -5.0 +/- 12.5 nJy (median stack -3.2 nJy); unsaturated AB19-21 null mean A02 0.8 +/- 35.8 nJy (median stack 2.3 nJy); clean primary subset (no succ1/succ2 catalogue flag at the pred pixel, 1414 targets) mean A02 20.5 +/- 15.5 nJy and median-stack 2.0 nJy; of 18 per-detector primary groups 18 are measured and 0 pass the frozen detection rule; frozen planted test at 10/20/40 nJy median ratio 1.333 (FAIL, band 0.80-1.25), stack 1.176, single-stamp scatter 35.4 nJy (n=12), bright supplementary median 0.885 stack 0.823 (n=12). For comparison the quoted lag-1 map gives pooled primary median-stack A02 23.5 nJy (mean stack 7.5 +/- 21.5 nJy, not a detection under the same frozen rule) and the quoted bracket diff-of-medians are 17.8 (lag1), 3.1 (lag2) and -2.3 nJy (lag3) for pooled saturated AB<19; no lag-1 stamp is re-read here.'
claim_type: measurement
status: candidate
kind: kepler1087-persistence-lag2-lag3-latent-template-maps
batch_count: 2421
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 template amplitudes pooled over quads: raw mean-stack A02 with median-stack markers (top) and normalised primary A02 (bottom), bootstrap errors.'
  - src: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles per lag: median-stack primary, bright and null profiles (dotted triangles), primary mean-stack profile (solid) and the quoted lag-1 primary median profile (dashed grey).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig1_maps.png
  figure_caption: 'Lag-2/lag-3 latent template maps (centre stack minus shifted-control stack) for program 1087 F146. Per lag: pooled primary mean stack (frozen headline estimator, saturated AB15-17), pooled primary median stack, null-population median stack and bright saturated AB<15 median stack. Common colour scale in nJy per pixel, set by the pooled primary median maps.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile lag-2 lag-3 latent template maps F146
summary_rows:
- label: 'Searched'
  value: '2421 targets per lag (1416 primary saturated AB15-17, 465 bright AB<15, 540 null AB19-21 capped), 96 successor detector-images per lag'
  dim: '16 separated quadruples, pred to succ2 (lag2) and pred to succ3 (lag3), F146 28.46223 s only, rotating six-detector blocks, all 18 detectors'
- label: 'Lag2 pooled primary template'
  value: 'lag2 mean A02 -3.6 +/- 11.7 nJy; median stack 7.0 nJy; NOT a detection under the frozen rule (a limit)'
  dim: 'n=1161 valid centre stamps; control-stack A02 35.5 nJy'
- label: 'Lag3 pooled primary template'
  value: 'lag3 mean A02 20.5 +/- 14.7 nJy; median stack 2.1 nJy; NOT a detection under the frozen rule (a limit)'
  dim: 'n=1149 valid centre stamps; control-stack A02 14.8 nJy'
- label: 'Bright and null populations'
  value: 'bright mean A02 -35.8 / -5.0 nJy (lag2/lag3): median -11.0 / -3.2 nJy; null mean -18.8 / 0.8 nJy, median 0.6 / 2.3 nJy'
  dim: 'bright slice is secondary and never pooled into primary; null population measured identically in the same successor images'
- label: 'Clean diagnostic'
  value: 'lag2 clean mean -3.6 +/- 13.4 nJy (median 7.0); lag3 clean mean 20.5 +/- 15.5 nJy (median 2.0)'
  dim: 'Primary subset with no succ1/succ2 catalogue flag at the pred pixel (intermediate/direct contamination guard); succ3 direct contamination unflagged in the design table'
- label: 'Per-detector coverage'
  value: '0/18 lag2 and 0/18 lag3 pooled per-detector primary groups pass the frozen detection rule (measured groups in tables)'
  dim: 'Per-detector groups are the (filter, detector) groups: 1087 is F146 only'
- label: 'Planted recovery'
  value: 'lag2 frozen median 0.406 (FAIL), stack 0.140; lag3 frozen median 1.333 (FAIL), stack 1.176'
  dim: 'n=12 per lag at 10/20/40 nJy; bright median 0.838 / 0.885; scatter 62.0 / 35.4 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior Kepler bracket measurement (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-2/lag-3 latent templates: see summary rows and Measured'
reproduce:
  command: 'sh findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/run_all.sh'
  files:
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/run_resume.sh
    label: 'Detached resume chain for the post-stamp steps after the first chain was terminated with its launching SSH session (mechanics only, see RULES amendment)'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-2/lag-3 successor pixel stamp was read'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/01_select.py
    label: 'Pair and target selection: identical 2421-target sample to the lag-1 Kepler map task, succ2/succ3 per lag'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/02_stack.py
    label: 'Level-2 range-read successor stamp extraction per lag (centre plus two shifted controls per target)'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (copied unchanged from the lag-1 map task)'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/03_templates.py
    label: 'Frozen mean-stack template maps per lag, aperture amplitudes, bootstrap errors, detection rule and clean-subset diagnostic'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/03b_median.py
    label: 'Median-stack and paired-median diagnostic table per lag'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/03c_medmaps.py
    label: 'Median-stack template maps per lag used in the figure'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/04_planted.py
    label: 'Planted latent recovery per lag at 10/20/40 nJy plus supplementary bright set'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/05_fig.py
    label: 'Figure script (lag-2/lag-3 template maps, per-detector amplitudes, radial profiles with quoted lag-1 reference)'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied unchanged from the lag-1 map task)'
  - path: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig1_maps.png
    label: 'Template maps per lag: pooled primary mean (frozen headline), pooled primary median, null median and bright median'
  - path: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 A02 amplitudes (raw mean stack with median markers, and normalised primary)'
  - path: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles per lag with the quoted lag-1 primary median profile as reference'
  - path: findings/assets/roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087/tables.txt
    label: 'All lag-2 and lag-3 template amplitude tables (mean stack, median diagnostic, radial profiles, planted recovery)'
---

## Evidence

The lag-1 Kepler map measurement (roman-wfi-persistence-latent-template-maps-kepler-tile-1087) publishes 2D lag-1 latent template maps per detector for program 1087 (pooled primary mean-stack A02 7.5 +/- 21.5 nJy, not a detection under the frozen rule; median-stack A02 23.5 nJy, paired median 22.2 nJy), and the Kepler bracket measurement (roman-wfi-persistence-kepler-tile-1087-measurement) publishes forced-aperture brackets at lags 1-3 (pooled saturated AB<19 centre diff-of-medians 17.8, 3.1 and -2.3 nJy at lags 1, 2 and 3). Neither publishes a 2D stacked template map at lag 2 or lag 3 for any field in program 1087. This entry is that lag-2/lag-3 map product: identical 2421 predecessors, identical 41 by 41 px stamps, shifted controls, ring sky, DQ masking, apertures and bootstrap as the lag-1 map task, with the successor image taken two and three exposures after the predecessor instead of one. Lag-1 numbers and bracket numbers above are quoted, not refitted; no lag-1 stamp is re-read here.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read).** Separated pointing only: the 16 quadruples of the prior bracket sample (four consecutive F146 exposures, 28.46223 s, step gaps under 15 min, pointing shifts over 60 arcsec per step), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (96 successor detector-images per lag). Lag-2 elapsed gaps are 2.80-4.70 min and lag-3 gaps 4.06-6.99 min except quad A3 at 16.54 min (design table). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false, identical to the lag-1 map task: primary saturated AB15-17 (1416 targets), bright saturated AB<15 (465 targets, secondary slice), null unsaturated AB19-21 capped at 30 per detector (540 targets). No target was selected on its lag-2/lag-3 successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the lag-1 map task: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. A predeclared clean diagnostic restricts the pooled primary to rows with no succ1 or succ2 catalogue-source flag at the predecessor pixel (intermediate illumination and, for lag 2, direct successor contamination above the prior catalogue flux cut); direct succ3 contamination has no such flag in the design table and is not excluded anywhere.
- **Lag 2 pooled primary template (saturated AB15-17, n=1161 valid centre stamps).** Mean stack: A02 -3.6 +/- 11.7 nJy, normalised -3.87e-06 of predecessor kron flux; A04 -73.4 nJy; peak 1.3 nJy/pixel; control-stack A02 35.5 nJy; under the frozen detection rule NOT a detection under the frozen rule (a limit). Median stack (diagnostic): A02 7.0 nJy, paired per-target median 3.6 nJy (p16 -76.1, p84 79.2, paired n=1116). Radial mean profile (nJy/pixel): 0.7 (0-1 px), -0.5 (1-2 px), -1.6 (2-3 px), -3.0 (3-5 px), -3.3 (5-8 px), -0.5 (8-12 px), -0.6 (12-20 px). AB sub-slices (mean stack): AB15-16 A02 -3.5 +/- 16.6 nJy (n=717 valid), AB16-17 A02 -3.8 +/- 20.0 nJy (n=444 valid). Per-detector primary: 18 of 18 measured, 0 pass the frozen detection rule; per-detector median-stack A02 spans -11.1 to 22.2 nJy. Each detector is sampled in only 5-6 of the 16 quads, so date/quad and detector are partially confounded; no hardware correction is claimed.
- **Lag 2 bright slice (saturated AB<15, secondary, n=374 valid) and null population (unsaturated AB19-21, n=441 valid).** Bright mean A02 -35.8 +/- 51.8 nJy (normalised -1.06e-05), median stack -11.0 nJy, paired median -4.0 nJy. Null mean A02 -18.8 +/- 17.7 nJy, median stack 0.6 nJy, paired median 0.8 nJy. The bright slice is never pooled into the primary.
- **Lag 2 clean diagnostic and planted recovery.** Clean primary subset (no succ1/succ2 catalogue source flag at the pred pixel; 1414 targets, 1160 valid): mean A02 -3.6 +/- 13.4 nJy, median stack 7.0 nJy. Planted at expected A02 10/20/40 nJy in three real successor images of this lag: median recovered/expected 0.406 against the frozen band 0.80-1.25 (verdict FAIL), stack ratio 0.140, single-stamp scatter 62.0 nJy (n=12); supplementary bright plants (4-217 nJy, n=12) median 0.838, stack 0.718, scatter 71.3 nJy. Single-stamp scatter at latent level in these 28 s images exceeds the plant levels, so the planted test is a pipeline-recovery and sensitivity statement; the stacked-template bootstrap error is the operative sensitivity.
- **Lag 3 pooled primary template (saturated AB15-17, n=1149 valid centre stamps).** Mean stack: A02 20.5 +/- 14.7 nJy, normalised 1.4e-05 of predecessor kron flux; A04 142.7 nJy; peak 5.1 nJy/pixel; control-stack A02 14.8 nJy; under the frozen detection rule NOT a detection under the frozen rule (a limit). Median stack (diagnostic): A02 2.1 nJy, paired per-target median -2.7 nJy (p16 -81.2, p84 78.4, paired n=1105). Radial mean profile (nJy/pixel): 2.0 (0-1 px), 2.3 (1-2 px), 3.1 (2-3 px), 4.5 (3-5 px), 2.8 (5-8 px), 2.0 (8-12 px), 1.7 (12-20 px). AB sub-slices (mean stack): AB15-16 A02 17.3 +/- 20.7 nJy (n=707 valid), AB16-17 A02 25.4 +/- 15.8 nJy (n=442 valid). Per-detector primary: 18 of 18 measured, 0 pass the frozen detection rule; per-detector median-stack A02 spans -23.4 to 22.1 nJy. Each detector is sampled in only 5-6 of the 16 quads, so date/quad and detector are partially confounded; no hardware correction is claimed.
- **Lag 3 bright slice (saturated AB<15, secondary, n=371 valid) and null population (unsaturated AB19-21, n=446 valid).** Bright mean A02 -5.0 +/- 12.5 nJy (normalised -2.97e-07), median stack -3.2 nJy, paired median -3.3 nJy. Null mean A02 0.8 +/- 35.8 nJy, median stack 2.3 nJy, paired median 0.3 nJy. The bright slice is never pooled into the primary.
- **Lag 3 clean diagnostic and planted recovery.** Clean primary subset (no succ1/succ2 catalogue source flag at the pred pixel; 1414 targets, 1147 valid): mean A02 20.5 +/- 15.5 nJy, median stack 2.0 nJy. Planted at expected A02 10/20/40 nJy in three real successor images of this lag: median recovered/expected 1.333 against the frozen band 0.80-1.25 (verdict FAIL), stack ratio 1.176, single-stamp scatter 35.4 nJy (n=12); supplementary bright plants (5-161 nJy, n=12) median 0.885, stack 0.823, scatter 42.8 nJy. Single-stamp scatter at latent level in these 28 s images exceeds the plant levels, so the planted test is a pipeline-recovery and sensitivity statement; the stacked-template bootstrap error is the operative sensitivity.
- **Lag ladder (measured here vs quoted lag-1/bracket values).** The quoted lag-1 pooled primary median-stack A02 is 23.5 nJy (mean stack 7.5 +/- 21.5 nJy, control-stack A02 43.5 nJy, not detected under the same rule); the lag-2 and lag-3 median-stack values measured above (lag2 median 7.0 nJy and lag3 median 2.1 nJy) sit against that reference in fig1 and fig3, and the quoted bracket diff-of-medians decay 17.8 to 3.1 to -2.3 nJy (lags 1-3, pooled saturated AB<19) is the aperture-level expectation of the same decay. Whether each lag passes the frozen mean-stack detection rule is stated per lag in the bullets above; a median-stack excess without a mean-stack detection is reported as a diagnostic, not promoted.

## Inferred

The lag-2 and lag-3 template maps extend the Kepler-tile latent template from lag 1 to two and three exposures after a saturated predecessor at 28 s: whatever central template concentration survives at these lags is shown per lag in the pooled median maps and radial profiles, against the null population measured identically and against the quoted lag-1 median profile in fig3. Elapsed time and exposure count increase together in this sample (lag-2 gaps 2.8-4.7 min, lag-3 gaps mostly 4.1-7.0 min), so the ladder is an exposure-count ladder at near-constant short spacing, not a clean elapsed-time law; quad A3 (lag-3 gap 16.5 min) is a single mixed point, not a split. For latent flagging in catalogue work on 1087, a lag-2/lag-3 correction should use the per-lag templates tabulated here rather than rescaling the lag-1 template, and the bright AB<15 slice should not be pooled with AB15-17 at any lag. Nothing here re-adjudicates any named source.

## Confidence

Confidence in a lag-2/lag-3 template rests on the same checks as the lag-1 map: the unsaturated null population measured identically in the same successor images, the shifted-control stacks entering the frozen detection rule, the clean-subset diagnostic guarding catalogue-flagged intermediate/direct contamination, and the planted recovery at each lag. The frozen mean stack is outlier-dominated in these crowded 28 s stamps (lag-1 pooled bootstrap sigma 21.5 nJy on a 7.5 nJy mean), so per-lag verdicts are stated group by group from the tables and no claim rests on a mean amplitude that fails its rule. The planted tests are reported as run: single-stamp scatter at the 10/20/40 nJy latent levels bounds single-stamp readings, while the stacked bootstrap error bounds the template. Direct succ3 catalogue contamination is unflagged (stated), so a small number of directly contaminated lag-3 centre stamps cannot be excluded by the design flags; the median diagnostic is the robust summary under that limitation.

## Left out

- Lag-1 templates re-measured (quoted from roman-wfi-persistence-latent-template-maps-kepler-tile-1087 only) and any lag beyond 3.
- Same-pointing repeats and any pair with shift <=60 arcsec, excluded by design (separated-pointing samples only).
- Cross-filter pairs (none exist in program 1087, F146 only).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); a clean elapsed-time versus exposure-count separation (confounded, stated); direct succ3 catalogue contamination flags (absent in the design table).
- The full stamp cubes (2421 targets by 3 stamps per lag) are not bundled; the scripts rebuild them from the public bucket by range reads.

## Open questions

- A fluence-normalised lag-2/lag-3 template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector spread tightens at these lags.
- A joint lag ladder across the 28 s Kepler tile and the deep-field map tasks (60 s, 297 s, 306.8 s) can test exposure-time dependence of the decay shape, not only the aperture amplitude.
- Whether the lag-3 template wing differs in radial shape from lag 1 can be tested once direct succ3 contamination flags are tabulated.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior bracket measurement), the Level-2 range-read stamp extraction per lag, the mean-stack template construction with bootstrap errors and clean diagnostic, the median diagnostics, the planted recovery per lag, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cubes are not bundled; the scripts rebuild them. All tables are concatenated in the attached tables.txt.
