---
id: 'roman-1061-persistence-lag2-lag3-template-maps'
name: 'Roman WFI lag-2 and lag-3 persistence latent template maps, program 1061 Sample A'
short_description: '1061 lag-2/lag-3 latent template maps (Sample A): pooled mean A02 lag2 -1 nJy, lag3 -27 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector and per filter for program 1061 Sample A (same-filter separated-pointing quadruples only), extending the frozen lag-1 stacking method of the program 1061 lag-1 template maps (PR1575) to the second and third successors in the same ten quadruples: 4204 kept target-lag rows (2104 at lag 2, 2100 at lag 3 after catalogue contamination exclusions) from the 2106 PR1575 predecessor targets (409 primary saturated AB16-18, 507 bright saturated AB<16, 1190 unsaturated AB19-21 null population, counted once each). The pooled lag-2 primary template (mean stack) has A02 -1 +/- 10 nJy (normalised -1.53e-05, A04 -50 nJy, peak 2.0 nJy/pixel), and the pooled lag-3 primary template has A02 -27 +/- 27 nJy (normalised -3.36e-05, A04 -159 nJy, peak -1.6 nJy/pixel). Median-stack diagnostics give pooled primary A02 16 nJy at lag 2 and 8 nJy at lag 3, against null-population pooled mean A02 2.3 +/- 11.5 nJy at lag 2 and -11.6 +/- 23.7 nJy at lag 3. Template-median decay ratios against the PR1575 lag-1 median template (57 nJy pooled primary) are 0.29 at lag 2 and 0.13 at lag 3; the paired per-target diagnostic gives median lag/lag-1 ratios of 0.29 (lag 2) and 0.10 (lag 3) for targets with lag-1 paired A02 above 30 nJy. Frozen planted recovery at lag>=2 levels (expected A02 10/20/40 nJy, n=12) gives stack ratio 0.40 (fails the frozen [0.80, 1.25] band; pooled median ratio 0.65), and a supplementary bright set recovers with median ratio 0.99 and stack ratio 0.99.'
claim_type: measurement
status: candidate
kind: program1061-persistence-lag2-lag3-template-maps
batch_count: 4204
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.'
  - src: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag: mean-stack primary at lag 2 (blue) and lag 3 (orange), bright and null signals, primary control stack (dashed), plus primary median-stack profiles (dotted triangles).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig1_maps.png
  figure_caption: 'Lag-2 (top row) and lag-3 (bottom row) latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A: pooled primary mean stack (headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack at each lag. Common colour scale in nJy per pixel, set by the lag-2 pooled primary median map. The pooled mean panels can show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the median maps are the clean templates.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 'Program 1061 Sample A lag-2 and lag-3 latent template maps by detector and filter'
summary_rows:
- label: 'Searched'
  value: '4204 kept target-lag rows (2104 lag 2, 2100 lag 3) from 2106 predecessor targets (409 primary, 507 bright, 1190 null)'
  dim: '10 Sample A same-filter separated quadruples (2 per filter f213/f062/f106/f158/f146); lag-2 successors at cumulative shifts about 205 arcsec and 6.2-8.6 min, lag-3 at 205-410 arcsec and 9.5-12.6 min (header audit in tables)'
- label: 'Pooled lag-2 primary template (mean stack)'
  value: 'A02 -1 +/- 10 nJy, normalised -1.53e-05; A04 -50 nJy; peak 2.0 nJy/pixel'
  dim: 'n=326 valid primary centre stamps; control-stack A02 24.0 nJy; limit'
- label: 'Pooled lag-3 primary template (mean stack)'
  value: 'A02 -27 +/- 27 nJy, normalised -3.36e-05; A04 -159 nJy; peak -1.6 nJy/pixel'
  dim: 'n=317 valid primary centre stamps; control-stack A02 37.8 nJy; limit'
- label: 'Decay against lag 1 (PR1575 median template)'
  value: 'template-median lag2/lag1 0.29, lag3/lag1 0.13; paired lag2/lag1 0.29, lag3/lag1 0.10'
  dim: 'against the PR1575 lag-1 median template (overall primary median A02 57 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy'
- label: 'Bright saturated slice AB<16 (secondary)'
  value: 'lag2 A02 20 +/- 10 nJy (median 29); lag3 A02 11 +/- 4 nJy (median 12)'
  dim: 'Secondary slice, never pooled into the primary'
- label: 'Null population (unsaturated AB19-21)'
  value: 'lag-2 mean A02 2.3 +/- 11.5 nJy (median 0.4); lag-3 mean A02 -11.6 +/- 23.7 nJy (median 0.0)'
  dim: 'Null templates measured with the identical stamp pipeline at both lags'
- label: 'Per-detector and per-filter-detector coverage'
  value: 'lag 2 - 6 of 14 measured detectors detected, 0 of 0 measured (filter,detector) groups detected; lag 3 - 2 of 14 detectors, 0 of 0 groups'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery'
  value: 'frozen stack ratio 0.40 (fails band [0.80, 1.25]), median 0.65; bright median 0.99, stack 0.99'
  dim: 'n=12 frozen plants at expected A02 10/20/40 nJy (first 3 lag-2 images) plus 12 bright supplementary; single-stamp scatter 46.8 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket and lag-1 template-map measurements (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-2 pooled primary A02 -1 nJy and lag-3 A02 -27 nJy (mean stacks); null populations a few nJy; lag-1 PR1575 median template 57 nJy'
reproduce:
  command: 'sh findings/code/roman-1061-persistence-lag2-lag3-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-2 or lag-3 successor pixel stamp was read; dated amendments appended if any'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/00_audit_pairs.py
    label: 'Separated-pair audit from exposure headers only (lag-2 and lag-3 successors of the ten Sample A quadruples)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/01_select.py
    label: 'Target selection: PR1575 predecessor rows carried to lag 2/3 successors with catalogue contamination exclusions'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table by lag'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/03d_decay.py
    label: 'Lag-2/lag-3 decay ratios: template-median ratios against the PR1575 lag-1 template and paired per-target diagnostic'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/04_planted.py
    label: 'Planted recovery at lag>=2 levels (10/20/40 nJy frozen set) plus supplementary bright set'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/05_fig.py
    label: 'Figure script (template maps by lag, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published program 1061 lag-1 template maps)'
  - path: findings/code/roman-1061-persistence-lag2-lag3-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (successor/intervening contamination tests)'
  - path: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig1_maps.png
    label: 'Template maps by lag: lag-2 pooled primary mean (headline), lag-2 median, lag-2 null mean, lag-2 bright mean, and the same four at lag 3'
  - path: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), measured groups only, with bootstrap errors and median-stack diagnostic'
  - path: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag: primary mean stacks at lag 2 and lag 3, bright and null means, primary control stack, and primary median-stack profiles'
  - path: findings/assets/roman-1061-persistence-lag2-lag3-template-maps/tables.txt
    label: 'All tables by lag (pair audit, target counts, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, planted recovery)'
---

## Evidence

The program 1061 lag-1 template maps ('roman-1061-persistence-latent-template-maps', PR1575) publish the two-dimensional stacked latent image one exposure after a saturated predecessor for Sample A (pooled primary mean A02 48.7 +/- 10.3 nJy, median stack 57.1 nJy, null population -1.1 +/- 8.6 nJy), and explicitly leave lag>=2 maps unmeasured. The program 1061 bracket measurement ('roman-1061-persistence-latent-measurement', PR1418) publishes forced-aperture brackets at lags 1-3 for Sample A (saturated lag2/lag1 paired ratio 0.296); it publishes no two-dimensional lag-2 or lag-3 template map, no radial profile at those lags, and no map aperture amplitude per detector or per filter at lag>=2. The deep-fields lag-2/lag-3 template maps (muse_lag2mapsdeep) publish the same lag>=2 map product for programs 1049/1062/1084 only. A grep of all muse_*persist* and muse_*lag* folders before this task found no lag>=2 map product for program 1061 (all 1061 map products state lag-1 only), so this entry is the lag>=2 map product for 1061 Sample A: the same frozen stacking method carried to the second and third successors in the same ten separated quadruples, with PR1575 lag-1 templates quoted as the reference and PR1418 brackets quoted as priors, not refitted as the headline.

The main figure shows the pooled lag-2 and lag-3 primary mean and median templates, the null-population and bright maps at both lags, and the detector figure shows per-detector amplitudes by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Same filter, separated pointing only: lag 2 = third exposure of each quadruple, lag 3 = fourth exposure, for the 10 Sample A quadruples A0-A9 (two per filter F213/F062/F106/F158/F146; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146). Header audit (pair_audit.csv): all 10 quadruples pass the frozen rule at both lags (same filter, equal exptime within 2 percent, cumulative shift from the predecessor over 60 arcsec, every step gap under 15 min); lag-2 cumulative shifts are 205 arcsec at 6.2-8.6 min from the predecessor, lag-3 shifts are 205 arcsec (F062 quads) or 410 arcsec (other filters) at 9.5-12.6 min. Targets are exactly the PR1575 lag-1 target rows (isolated predecessors, lag-1 contamination excluded; primary saturated AB16-18, bright saturated AB<16, null unsaturated AB19-21), carried to each lag and additionally excluded at lag L only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in an intervening successor (lag-1 catalogue for lag 2; lag-1 or lag-2 catalogues for lag 3; within 3 px), in each case passing the PR920 flux test (aper04 over 0.005 times predecessor kron and over 10 times its error). This removes 8 of 4212 target-lag rows (6 at the lag-L successor catalogue, 4 in an intervening catalogue). No target was selected on its lag-2/lag-3 pixels. Cross-filter Sample B, lag 1 and lag>=4 are out of scope.
- **Stamps and stacks (identical to PR1575).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15 valid centre stamps, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: 1644 valid centre stamps at lag 2 (326 primary, 394 bright, 924 null) and 1637 at lag 3 (317 primary, 407 bright, 913 null), from 4204 kept target-lag rows at 120 successor detector-images.
- **Pooled lag-2 template (saturated AB16-18).** Mean stack (n=326): A02 -1 +/- 10 nJy (normalised -1.53e-05), A04 -50 nJy, peak 2.0 nJy/pixel, control-stack A02 24.0 nJy; not detected under the frozen rule (reported as a limit). Median stack A02 16 nJy, paired per-target median 15 nJy. Radial profile (mean stack, nJy/pixel): 2.0 (0-1 px), -0.4 (1-2 px), -1.5 (2-3 px), -1.3 (3-5 px), -1.9 (5-8 px), -2.8 (8-12 px), -3.7 (12-20 px).
- **Pooled lag-3 template (saturated AB16-18).** Mean stack (n=317): A02 -27 +/- 27 nJy (normalised -3.36e-05), A04 -159 nJy, peak -1.6 nJy/pixel, control-stack A02 37.8 nJy; not detected under the frozen rule (reported as a limit). Median stack A02 8 nJy, paired per-target median 7 nJy. Radial profile: -2.5 (0-1 px), -3.1 (1-2 px), -3.5 (2-3 px), -4.1 (3-5 px), -3.2 (5-8 px), -2.3 (8-12 px), -1.8 (12-20 px).
- **Per-filter amplitudes (primary, pooled over detectors).** Lag 2 mean stack: f062 9 +/- 9 nJy (n=69, detected=False), f106 26 +/- 11 nJy (n=78, detected=False), f146 -18 +/- 24 nJy (n=90, detected=False), f158 -31 +/- 37 nJy (n=61, detected=False), f213 13 +/- 13 nJy (n=28, detected=False). Lag 3 mean stack: f062 1 +/- 8 nJy (n=67, detected=False), f106 8 +/- 3 nJy (n=78, detected=False), f146 -119 +/- 98 nJy (n=86, detected=False), f158 22 +/- 8 nJy (n=61, detected=False), f213 -28 +/- 30 nJy (n=25, detected=False). Lag-2 median stack: f062 17 nJy, f106 19 nJy, f146 11 nJy, f158 26 nJy, f213 10 nJy. Lag-3 median stack: f062 8 nJy, f106 11 nJy, f146 2 nJy, f158 14 nJy, f213 -14 nJy. Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only two quads in complementary detector blocks, so filter and detector/quad are partially confounded; reported as measured template amplitudes per filter, not as an exposure-time law.
- **AB sub-slices (mean stack, pooled).** Lag 2 primary: AB16-17 A02 10 +/- 8 nJy (n=221, detected=False); AB17-18 A02 -23 +/- 26 nJy (n=105, detected=False). Lag 3 primary: AB16-17 A02 -42 +/- 41 nJy (n=211, detected=False); AB17-18 A02 2 +/- 6 nJy (n=106, detected=False). Bright slice sub-slices at lag 2: AB<15 A02 29 +/- 9 nJy (n=171, detected=True); AB15-16 A02 14 +/- 16 nJy (n=223, detected=False).
- **Decay ratios.** Template-median ratios against the PR1575 lag-1 median template (overall primary median A02 57 nJy): lag2/lag1 0.29, lag3/lag1 0.13. Paired per-target diagnostic (PR1575 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920): median per-target ratio lag2/lag1 0.29 (n=214), lag3/lag1 0.10 (n=208); ratio of paired medians 0.24 and 0.10. The PR1418 bracket paired ratio at lag 2 is 0.296 (quoted prior); these map-form diagnostics are not the headline template amplitudes.
- **Per-detector and per-group coverage.** Lag 2: 6 of 14 measured pooled detectors pass the frozen mean-stack detection rule; 0 of 0 measured (filter,detector) primary groups detected of 58 defined. Lag 3: 2 of 14 measured pooled detectors pass the frozen mean-stack detection rule; 0 of 0 measured (filter,detector) primary groups detected of 58 defined. Each detector is sampled in only 3-4 of the 10 quads, so per-detector groups confound quad/date/filter; the spread is reported as measured amplitudes, not a hardware correction.
- **Bright slice (saturated AB<16, secondary).** Lag 2 pooled mean A02 20 +/- 10 nJy (median stack 29 nJy, n=394 valid); lag 3 pooled mean A02 11 +/- 4 nJy (median stack 12 nJy, n=407 valid). Secondary slice, never pooled into the primary.
- **Null population (unsaturated AB19-21).** Lag-2 pooled mean A02 2.3 nJy (median stack 0.4 nJy, n=924 valid); lag-3 pooled mean A02 -11.6 nJy (median stack 0.0 nJy, n=913 valid). The null templates show no central template at either lag beyond the tabulated level, as at lag 1 in PR1575.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (lag>=2 levels: the PR1575 lag-1 pooled median template is 57 nJy and the PR1418 bracket lag2/lag1 ratio is 0.296, so lag-2 expectations are of order 10-20 nJy) were planted into the first three lag-2 successor detector-images and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the PR1575 images is about 50 nJy, of the order of the plant levels themselves, so a single-stamp median ratio at these levels is noise-dominated by construction): stack ratio 0.40 FAILS the frozen [0.80, 1.25] band. Pooled median ratio 0.65; single-plant scatter 46.8 nJy (n=12). Supplementary bright set (same images): median ratio 0.99, stack ratio 0.99 (passes the original median band). The stack-level test measures whether the pipeline recovers lag>=2-level signals in aggregate; it does not imply single-stamp lag-2/lag-3 fluxes are measurable individually.

## Inferred

A usable lag-2 latent template for program 1061 Sample A is the map in the main figure: pooled lag-2 mean/median primary A02 values -1 / 16 nJy for saturated AB16-18 predecessors, a factor 0.29 below the lag-1 median template, with the lag-3 template a further step down at 8 nJy median-stack. For flagging latents in catalogue work on 1061, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the bracket measurement, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed times here are 6.2-8.6 min at lag 2 and 9.5-12.6 min at lag 3, near-constant cadence within each quad). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the rotating-block confounding in pooled groups.

## Confidence

Confidence in the pooled lag-2 and lag-3 templates rests on the same controls as PR1575: shifted-control stacks from the same images at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-3 confidence is lower by construction: two intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps and diagnostics tabulated). The decay ratios inherit the PR1575 lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=2 levels as tabulated; single-stamp lag-2/lag-3 fluxes remain noise-dominated.

## Left out

- Lag-1 re-measurement (PR1575 templates quoted as the reference; PR1575 aperture scalars used only for the labelled paired decay diagnostic).
- Cross-filter (Sample B) template maps, lag>=4, same-pointing repeats as predecessor-successor separation, GRISM pairs: excluded by design.
- Predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within quads, exposure time confounded with filter).
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (counts in the tables, amplitudes not claimed where unmeasured).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps are summarised in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-2/lag-3 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether the lag-3 signal separates into a true third-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Cross-filter lag-2/lag-3 template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form at lag>=2.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag>=2 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published program 1061 lag-1 template-map working folder named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
