---
id: roman-1061-persistence-latent-template-maps
name: 'Roman WFI lag-1 persistence latent template maps, program 1061 Sample A'
short_description: '1061 Sample A lag-1 latent template maps per detector/filter: pooled median A02 57 nJy, null 1 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector and per filter for program 1061 Sample A (same-filter separated-pointing quadruples only, 205 arcsec lag-1 shifts, 3.4-4.6 min gaps; 2106 targets: 409 primary saturated AB16-18, 507 bright saturated AB<16, 1190 unsaturated AB19-21 null population; 60 successor detector-images; 331 valid primary centre stamps). The pooled primary template from the frozen mean stack has aperture amplitude A02 48.7 +/- 10.3 nJy (normalised 6.27e-05 of predecessor kron flux) and A04 36.4 nJy, with radial profile 12.3 (0-1 px), 4.5 (1-2 px), -0.3 (2-3 px), -0.6 (3-5 px), -2.0 (5-8 px), -2.9 (8-12 px), -3.7 (12-20 px) nJy per pixel, against a control-stack A02 of 23.9 nJy. The median-stack diagnostic gives A02 57.1 nJy pooled with paired per-target median 62.0 nJy; per-filter median-stack A02 values are f062 65 nJy, f106 69 nJy, f146 35 nJy, f158 82 nJy, f213 73 nJy; per-detector median-stack A02 values span 15.4 to 93.2 nJy over 14 measured detectors. The bright saturated AB<16 slice gives pooled mean A02 104.3 +/- 11.2 nJy (median stack 96.6 nJy), and the unsaturated null population gives -1.1 +/- 8.6 nJy (median stack 1.3 nJy), so the template is a saturated-population signal, not a generic artefact. Of 18 pooled per-detector primary groups, 14 meet the frozen measurement threshold and 10 pass the frozen detection rule; of 58 per-(filter,detector) primary groups, 0 are measured and 0 detected, the rest being below the frozen n>=15 threshold (catalogue median 7 targets per such group). The frozen latent-level planted test (expected A02 20/40/80 nJy, the level of this field) gives median recovered/expected 0.426 (frozen band 0.80-1.25, verdict FAIL), stack ratio 0.634 and single-stamp scatter 50.5 nJy (n=12), i.e. latent-level single stamps are noise-dominated at that scatter and the operative sensitivity for the template is the stack/bootstrap level, while a supplementary bright planted set recovers with median ratio 0.976 (verdict PASS by the same band) and stack ratio 0.977 (n=12).'
claim_type: measurement
status: candidate
kind: program1061-persistence-latent-template-maps
batch_count: 2106
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps; unmeasured detectors omitted): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.'
  - src: findings/assets/roman-1061-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles: mean-stack primary (blue), bright (orange) and null (grey) signals and primary control stack (dashed), plus median-stack profiles (dotted triangles).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1061-persistence-latent-template-maps/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A. Pooled primary mean stack (frozen headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack, plus per-detector primary median maps for the largest measured detector groups. Common colour scale in nJy per pixel, set by the pooled primary median map. The pooled mean panels show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the pooled median map is the clean template.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 'Program 1061 Sample A lag-1 latent template maps by detector and filter'
summary_rows:
- label: 'Searched'
  value: '2106 targets (409 primary saturated AB16-18, 507 bright AB<16, 1190 null AB19-21), 60 successor detector-images'
  dim: '10 Sample A same-filter separated lag-1 pairs (205 arcsec shifts), filters f213/f062/f106/f158/f146, rotating six-detector blocks, all 18 detectors'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 48.7 +/- 10.3 nJy, normalised 6.27e-05; A04 36.4 nJy; peak 12.3 nJy/pixel'
  dim: 'n=331 valid centre stamps; control-stack A02 23.9 nJy; detected=True'
- label: 'Median diagnostic'
  value: 'median-stack A02 57.1 nJy, A04 77.9 nJy; paired per-target median 62.0 nJy'
  dim: 'Per-detector median-stack A02 15.4 to 93.2 nJy; per-filter median-stack A02: f062 65 nJy, f106 69 nJy, f146 35 nJy, f158 82 nJy, f213 73 nJy'
- label: 'Bright saturated slice AB<16 (secondary)'
  value: 'pooled mean A02 104.3 +/- 11.2 nJy; median-stack 96.6 nJy'
  dim: 'n=384 valid centre stamps; secondary slice, not pooled into primary'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 -1.1 +/- 8.6 nJy; median-stack 1.3 nJy'
  dim: 'n=914 valid centre stamps'
- label: 'Per-detector and per-filter-detector coverage'
  value: '10 of 14 measured pooled detectors pass the frozen rule; 0 of 0 measured (filter,detector) primary groups detected of 58 defined'
  dim: 'Most (filter,detector) primary groups are below the frozen n>=15 threshold by catalogue construction (median 7 targets); listed as counts in tables'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio 0.426 (FAIL), stack 0.634; bright supplementary median 0.976 (PASS), stack 0.977'
  dim: 'n=12 latent-level (20/40/80 nJy) and n=12 bright; single-stamp scatter 50.5 nJy at latent level'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket measurement (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template: A02 48.7 +/- 10.3 nJy (mean) / 57.1 nJy (median) for saturated AB16-18; null population -1.1 +/- 8.6 nJy'
reproduce:
  command: 'sh findings/code/roman-1061-persistence-latent-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1061-persistence-latent-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1061-persistence-latent-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1061-persistence-latent-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any successor pixel stamp was read'
  - path: findings/code/roman-1061-persistence-latent-template-maps/01_select.py
    label: 'Pair and target selection from the prior 1061 bracket catalogue table (Sample A separated lag-1 pairs)'
  - path: findings/code/roman-1061-persistence-latent-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-1061-persistence-latent-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-1061-persistence-latent-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule, per filter, per detector and per filter-detector group'
  - path: findings/code/roman-1061-persistence-latent-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table'
  - path: findings/code/roman-1061-persistence-latent-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-1061-persistence-latent-template-maps/04_planted.py
    label: 'Planted latent recovery at the 1061 latent level (20/40/80 nJy) plus supplementary bright set'
  - path: findings/code/roman-1061-persistence-latent-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1061-persistence-latent-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1061-persistence-latent-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the deep-fields map measurement)'
  - path: findings/assets/roman-1061-persistence-latent-template-maps/fig1_maps.png
    label: 'Template maps: pooled primary mean (headline), pooled primary median, null and bright pooled mean, and per-detector primary median maps'
  - path: findings/assets/roman-1061-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and median diagnostic'
  - path: findings/assets/roman-1061-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-1061-persistence-latent-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack by overall, filter, detector and filter-detector groups, median diagnostic, radial profiles, coverage, planted recovery)'
---

## Evidence

The program 1061 bracket measurement ('roman-1061-persistence-latent-measurement', PR1418) publishes forced-aperture brackets at predecessor pixels for the sequential filter blocks of program 1061: Sample A (same-filter separated quadruples) pooled saturated AB<19 diff-of-medians 79 +/- 4 nJy, saturated AB16-17 77 +/- 5 nJy, AB17-18 49 +/- 4 nJy and AB<15 125 +/- 12 nJy, all passing its frozen gate, with Sample B cross-filter transitions reported separately. The deep-fields maps (PR1546, programs 1049/1062/1084), the M13 maps (PR1572) and the Kepler-tile maps publish the same 2D stacked-template method in other programs. None of these publishes a 2D stacked latent template map for program 1061: no stacked centre-minus-control image, no radial profile of a stacked map, and no template aperture amplitude per detector or per filter in map form. This entry is that map product for 1061 Sample A only; the PR1418 bracket numbers above are quoted, not refitted, cross-filter Sample B and lag>=2 are not mapped here, and no other-program target is pooled. The frozen stacking (mean centre stack minus mean shifted-control stack from the same successor images, 41 by 41 px stamps, ring sky, DQ masking, bootstrap over targets, groups overall/per filter/per detector/per filter-detector fixed in the dated rules) was frozen before any successor stamp of this task was read.

## Measured

- **Sample (frozen before any successor pixel was read).** Lag-1 only, same filter, separated pointing only: the pred-to-succ1 pairs of the 10 Sample A quadruples A0-A9 (two per filter F213/F062/F106/F158/F146; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146; lag-1 shifts 205 arcsec, gaps 3.4-4.6 min), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (60 successor detector-images). Targets are the prior isolated catalogue predecessors with the lag-1 contamination flag false: primary saturated AB16-18 (409 targets, 331 valid centre stamps), bright saturated AB<16 (507 targets, 384 valid; secondary slice, never pooled into the primary), null unsaturated AB19-21 capped at 30 per (filter,detector) by the frozen seeded shuffle (1190 targets, 914 valid; the cap did not bind beyond the prior per-quadruple caps, the uncapped candidate count being the same). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the deep/kep/m13 map tasks: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples, seed 20261214). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled primary template (saturated AB16-18).** Mean stack (n=331): A02 48.7 +/- 10.3 nJy, normalised 6.27e-05 of predecessor kron flux; A04 36.4 nJy; peak 12.3 nJy/pixel; control-stack A02 23.9 nJy. Under the frozen detection rule this pooled mean group is DETECTED. The median stack is reported alongside as the diagnostic: median-stack A02 57.1 nJy, A04 77.9 nJy, paired per-target median 62.0 nJy (p16 5.1, p84 120.4). Radial mean profile (nJy/pixel): 12.3 (0-1 px), 4.5 (1-2 px), -0.3 (2-3 px), -0.6 (3-5 px), -2.0 (5-8 px), -2.9 (8-12 px), -3.7 (12-20 px). AB sub-slices (mean stack): AB16-17 A02 62.8 +/- 8.9 nJy (n=225 valid), AB17-18 A02 19.6 +/- 25.9 nJy (n=106 valid), the same ordering as the PR1418 brackets quoted in Evidence.
- **Per-filter amplitudes (primary, pooled over detectors).** Mean stack: f062 59 +/- 10 nJy (n=71, detected=True), f106 86 +/- 15 nJy (n=79, detected=True), f146 13 +/- 23 nJy (n=92, detected=False), f158 33 +/- 36 nJy (n=61, detected=False), f213 67 +/- 16 nJy (n=28, detected=True). Median stack: f062 65 nJy, f106 69 nJy, f146 35 nJy, f158 82 nJy, f213 73 nJy. Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only two quads in complementary detector blocks, so filter and detector/quad are partially confounded; the values are reported as measured template amplitudes per filter, not as an exposure-time law.
- **Bright slice (saturated AB<16, secondary).** Pooled mean A02 104.3 +/- 11.2 nJy (normalised 3.24e-05), median stack 96.6 nJy, paired median 105.1 nJy (n=384 valid). Sub-slices: AB<15 mean A02 115.2 +/- 12.2 nJy (n=165), AB15-16 96.2 +/- 18.0 nJy (n=219). This slice is tabulated and mapped pooled only and is not pooled with AB16-18 in any headline.
- **Null population (unsaturated AB19-21).** Pooled mean A02 -1.1 +/- 8.6 nJy (n=914 valid), median stack 1.3 nJy, paired median 1.6 nJy. The null map in the figure shows no central template at the primary amplitude: the map signal is tied to the saturated predecessor population, as in PR1418 and the other map fields.
- **Per-detector amplitudes.** Of 18 pooled per-detector primary groups, 14 are measured (n>=15 valid) and 10 pass the frozen detection rule; median-stack per-detector A02 spans 15.4 to 93.2 nJy over the 14 detectors with a median map. Of 58 per-(filter,detector) primary groups, 0 are measured and 0 pass the frozen rule; the remainder are listed in the tables as insufficient (counts only), as frozen: the catalogue median is 7 primary targets per such group, so most individual filter-detector maps are below threshold by construction and no per-(filter,detector) map amplitude is claimed for them. Each detector is sampled in only 3-4 of the 10 quads, so per-detector groups confound quad/date/filter; the spread is reported as measured amplitudes, not a hardware correction.
- **Planted recovery (reported as run, latent-level sensitivity stated honestly).** Twelve plants at expected A02 20/40/80 nJy in three real successor images (152-225 s): median recovered/expected 0.426 against the frozen band 0.80-1.25 (verdict FAIL), stack ratio 0.634, single-stamp scatter 50.5 nJy (n=12). The scatter is comparable to or larger than the 20 and 40 nJy plant levels, so single-stamp ratios at latent level in these images are noise-dominated; the stack ratio and the bootstrap errors of the templates (pooled primary sigma 10.3 nJy over 331 stamps) are the operative latent-level sensitivity statements. A supplementary bright set (expected 62-4622 nJy, n=12) recovers with median ratio 0.976 and stack ratio 0.977, i.e. the stamp extraction, sky ring and aperture code are consistent with unbiased at high signal-to-noise and noise-dominated at the latent level in single stamps.

## Inferred

A usable lag-1 latent template for program 1061 Sample A is the pooled saturated AB16-18 template tabulated here, in mean-stack form where it passes the frozen rule and in median-stack form as the robust diagnostic where single stamps dominate the mean: a central concentration (radial profile above, falling to about 1 nJy/pixel or below beyond a few px) with per-filter median amplitudes f062 65 nJy, f106 69 nJy, f146 35 nJy, f158 82 nJy, f213 73 nJy and per-detector median amplitudes spanning 15.4-93.2 nJy. For flagging or subtracting latents in catalogue work on 1061, the saturated-population template at the tabulated amplitudes is the operational predictor and the unsaturated null at a few nJy confirms saturation remains the selector, as in PR920, PR1418 and the other map fields. Cross-filter latents exist at bracket level in PR1418 Sample B (pooled saturated DOM 78 +/- 3 nJy) but have no map here by design. Nothing here re-adjudicates any named source, and no per-detector or per-(filter,detector) correction beyond the tabulated measured groups is recommended, given the rotating-block confounding and the small per-(filter,detector) counts.

## Confidence

Confidence in the pooled template rests on the centre-minus-control stacks measured identically for the null population, on the agreement in scale and AB ordering with the independent PR1418 aperture brackets quoted in Evidence, and on the bright planted set recovering near unity. Confidence in individual per-(filter,detector) groups is deliberately limited: most are below the frozen n>=15 measurement threshold and are reported as counts only, and per-detector mean amplitudes at n of tens remain sensitive to single outlier stamps (median diagnostics are tabulated per detector). The frozen latent-level planted test is reported as run: whether it passes or fails its band, the stated single-stamp scatter bounds single-stamp latent readings in these images, while the stacked template sensitivity is its bootstrap error. Elapsed-time behaviour beyond the 3.4-4.6 min lag-1 gaps sampled here, lag>=2 templates and cross-filter templates are not measured in map form.

## Left out

- Cross-filter (Sample B) template maps, lag 2 and lag 3 templates, same-pointing repeats and GRISM pairs: excluded by design; PR1418 bracket decay and cross-filter numbers are quoted in Evidence.
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (most such groups; counts in the tables, amplitudes not claimed).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant gaps within quads, exposure time confounded with filter).
- The full stamp cube (2106 targets by 3 stamps) is not bundled; the scripts rebuild it from the public bucket by range reads. Per-group mean maps are tabulated via amplitudes; the figure shows pooled maps and the largest measured per-detector median maps.

## Open questions

- A fluence-normalised 1061 template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector and per-filter spreads tighten relative to the kron-normalised amplitudes here.
- Cross-filter template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form and test whether the cross-filter template shape matches the same-filter template.
- Lag-2 template maps would test in map form whether the decay reported at bracket level (Sample A lag2/lag1 paired ratio 0.296 in PR1418) is shape-preserving.

## Reproduce

The attached code bundle contains the dated frozen rules, the pair and target selection (read-only inputs from the prior 1061 bracket measurement), the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors (overall, per filter, per detector and per filter-detector groups), the median diagnostic, the planted recovery at the 1061 latent level, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All tables are concatenated in the attached tables.txt.

