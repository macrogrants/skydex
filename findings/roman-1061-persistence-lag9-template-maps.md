---
id: roman-1061-persistence-lag9-template-maps
name: 'Roman WFI lag-9 persistence latent template maps, program 1061 Sample A'
short_description: '1061 Sample A lag-9 latent template map: pooled primary mean A02 3 +/- 19 nJy, median stack 5 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-9 latent template maps per detector and per filter for program 1061 Sample A (same-filter separated-pointing quadruples only), extending the frozen lag-1 stacking method of the program 1061 lag-1 template maps (PR1575) and the lag-2/lag-3 template maps to the ninth following exposure in the five quadruples that pass the frozen pair rule at lag 9 (one per filter; the other five reach the next filter block or a GRISM exposure by the tenth position): 1039 kept target rows at lag 9 after catalogue contamination exclusions, from the 1048 PR1575 predecessor targets in those five quadruples (195 primary saturated AB16-18, 258 bright saturated AB<16, 595 unsaturated AB19-21 null population, counted once each, before the lag-9 contamination exclusions). The pooled lag-9 primary template (mean stack, n=158 valid centre stamps) has A02 3 +/- 19 nJy (normalised 3.76e-05, A04 50 nJy, peak 3.1 nJy/pixel, control-stack A02 17.8 nJy; not a detection under the frozen rule (a limit)), and the median-stack diagnostic gives pooled primary A02 5.0 nJy, against a null-population pooled mean A02 -4.3 +/- 4.2 nJy. Template-median decay ratios against the PR1575 lag-1 median template (57 nJy pooled primary) give lag9/lag1 0.09; against the quoted lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks (16.3, 7.5, 9.0, 4.6, 2.9, -1.3 and 2.3 nJy) the arithmetic lag9/lag2, lag9/lag3, lag9/lag4, lag9/lag5, lag9/lag6, lag9/lag7 and lag9/lag8 template-median ratios are 0.30, 0.66, 0.55, 1.07, 1.70, -3.70 and 2.16 (the lag9/lag7 denominator is negative, so that arithmetic ratio sign is plain); the paired per-target diagnostic gives a median lag9/lag1 ratio of 0.02 for targets with lag-1 paired A02 above 30 nJy. Frozen planted recovery at lag>=4 levels (expected A02 10/20/40 nJy, n=12) gives stack ratio 0.97 (passes the frozen [0.80, 1.25] band; pooled median ratio 1.89), and a supplementary bright set recovers with median ratio 1.01 and stack ratio 1.00.'
claim_type: measurement
status: candidate
kind: program1061-persistence-lag9-template-maps
batch_count: 1039
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1061-persistence-lag9-template-maps/fig2_detectors.png
    label: 'Per-detector lag-9 template amplitudes pooled over filters and quads, measured groups only (n>=15 valid centre stamps): normalised primary amplitude (top) and raw primary, bright and null A02 (bottom), with bootstrap errors and the primary median-stack diagnostic.'
  - src: findings/assets/roman-1061-persistence-lag9-template-maps/fig3_radial.png
    label: 'Pooled radial profiles at lag 9: mean-stack primary, bright and null signals, primary control stack (dashed), plus primary median-stack profile (dotted triangles).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1061-persistence-lag9-template-maps/fig1_maps.png
  figure_caption: 'Lag-9 latent template maps (centre stack minus shifted-control stack) for program 1061 Sample A: pooled primary mean stack (headline estimator, saturated AB16-18), pooled primary median stack, null-population mean stack and bright saturated AB<16 mean stack. Common colour scale in nJy per pixel, set by the lag-9 pooled primary median map. The pooled mean panels can show large-scale outlier structure away from centre (single-stamp sources in the 41 px window); the median map is the clean template.' 
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 'Program 1061 Sample A lag-9 latent template maps by detector and filter'
summary_rows:
- label: 'Searched'
  value: '1039 kept target rows at lag 9 from 1048 predecessor targets in the 5 lag-9-passing quadruples (195 primary, 258 bright, 595 null, pre-exclusion); 10 Sample A quadruples audited (2 per filter), lag-9 dt 28.01-37.87 min, cumulative shift 205-459 arcsec'
  dim: '5 of 10 Sample A same-filter separated quadruples pass at lag 9 (A0/A2/A4/A6/A8, one per filter f213/f062/f106/f158/f146); lag-9 successors at cumulative shifts 205-459 arcsec and 28.0-37.9 min (header audit in tables)'
- label: 'Pooled lag-9 primary template (mean stack)'
  value: 'A02 3 +/- 19 nJy, normalised 3.76e-05; A04 50 nJy; peak 3.1 nJy/pixel'
  dim: 'n=158 valid primary centre stamps; control-stack A02 17.8 nJy; not a detection under the frozen rule (a limit)'
- label: 'Decay against lag 1 (PR1575 median template)'
  value: 'template-median lag9/lag1 0.09; paired 0.02; lag9/lag2 0.30, lag9/lag3 0.66, lag9/lag4 0.55, lag9/lag5 1.07, lag9/lag6 1.70, lag9/lag7 -3.70, lag9/lag8 2.16 (arithmetic on quoted medians; lag-7 denominator negative)'
  dim: 'against the PR1575 lag-1 median template (overall primary median A02 57 nJy) and quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians 16.3/7.5/9.0/4.6/2.9/-1.3/2.3 nJy; paired diagnostic restricted to lag-1 paired A02 over 30 nJy'
- label: 'Bright saturated slice AB<16 (secondary)'
  value: 'lag9 mean A02 -83 +/- 56 nJy (median 2)'
  dim: 'Secondary slice, never pooled into the primary'
- label: 'Null population (unsaturated AB19-21)'
  value: 'lag9 mean A02 -4.3 +/- 4.2 nJy (median -0.8)'
  dim: 'Null template measured with the identical stamp pipeline at lag 9'
- label: 'Per-detector and per-filter-detector coverage'
  value: 'lag 9: 0 of 2 measured detectors detected, 0 of 0 measured (filter,detector) primary groups detected of 29 defined'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery'
  value: 'frozen stack ratio 0.97 (passes band [0.80, 1.25]), median 1.89; bright median 1.01, stack 1.00'
  dim: 'n=12 frozen plants at expected A02 10/20/40 nJy (first 3 lag-9 images) plus 12 bright supplementary; single-stamp scatter 46.0 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061 sequential filter blocks (Sample A same-filter quadruples); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior 1061 bracket and lag-1 template-map measurements (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-9 pooled primary mean A02 3 nJy, median stack 5 nJy; null population a few nJy; lag-1 PR1575 median template 57 nJy'
reproduce:
  command: 'sh findings/code/roman-1061-persistence-lag9-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1061-persistence-lag9-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-9 successor pixel stamp was read; dated amendments appended if any'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/00_audit_pairs.py
    label: 'Separated-pair audit from exposure headers only (lag-9 successors of the ten Sample A quadruples, five passing; lags 1-9 audited for sequence verification)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/01_select.py
    label: 'Target selection: PR1575 predecessor rows carried to lag-9 successors with catalogue contamination exclusions (successor plus eight intervening catalogues); also caches lag-9 catalogue positions for the planted test'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, at lag 9)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps at lag 9, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table at lag 9'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/03d_decay.py
    label: 'Lag-9 decay ratios: template-median ratio against the PR1575 lag-1 template and paired per-target diagnostic'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/04_planted.py
    label: 'Planted recovery at lag>=4 levels (10/20/40 nJy frozen set) plus supplementary bright set'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/05_fig.py
    label: 'Figure script (lag-9 template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published program 1061 lag-1 template maps)'
  - path: findings/code/roman-1061-persistence-lag9-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (successor/intervening contamination tests)'
  - path: findings/assets/roman-1061-persistence-lag9-template-maps/fig1_maps.png
    label: 'Lag-9 template maps: pooled primary mean (headline), pooled primary median, null mean and bright mean'
  - path: findings/assets/roman-1061-persistence-lag9-template-maps/fig2_detectors.png
    label: 'Per-detector lag-9 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), measured groups only, with bootstrap errors and median-stack diagnostic'
  - path: findings/assets/roman-1061-persistence-lag9-template-maps/fig3_radial.png
    label: 'Pooled radial profiles at lag 9: primary mean and median stacks, bright and null means, primary control stack'
  - path: findings/assets/roman-1061-persistence-lag9-template-maps/tables.txt
    label: 'All lag-9 tables (pair audit, target counts, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, planted recovery, quoted lag-1/2/3/4/5/6/7/8 references)'
---

## Evidence

The program 1061 lag-1 template maps ('roman-1061-persistence-latent-template-maps', PR1575) publish the two-dimensional stacked latent image one exposure after a saturated predecessor for Sample A (pooled primary mean A02 48.7 +/- 10.3 nJy, median stack 57.1 nJy, null population -1.1 +/- 8.6 nJy), and explicitly leave lag>=2 maps unmeasured. The program 1061 lag-2/lag-3 template maps publish the same two-dimensional product at the second and third successors (overall primary median stacks 16.3 nJy at lag 2 and 7.5 nJy at lag 3; pooled primary mean stacks not detected under the frozen rule at either lag), and state lag>=4 out of scope. The program 1061 lag-4 template maps ('roman-1061-persistence-lag4-template-maps') publish the same product at the fourth successor (pooled primary mean A02 -27.5 +/- 31.5 nJy, not detected under the frozen rule; median stack 9.0 nJy), and state lag>=5 out of scope. The program 1061 lag-5 template maps ('roman-1061-persistence-lag5-template-maps') publish the same product at the fifth successor (pooled primary mean A02 -10 +/- 14 nJy, not detected under the frozen rule; median stack 4.6 nJy), and state lag>=6 out of scope. The program 1061 lag-6 template maps ('roman-1061-persistence-lag6-template-maps') publish the same product at the sixth successor (pooled primary mean A02 -6.3 +/- 11.2 nJy, not detected under the frozen rule; median stack 2.9 nJy), and state lag>=7 out of scope. The program 1061 lag-7 template maps ('roman-1061-persistence-lag7-template-maps') publish the same product at the seventh successor (pooled primary mean A02 +34 +/- 46 nJy, not detected under the frozen rule; median stack -1.3 nJy), and state lag>=8 out of scope. The program 1061 lag-8 template maps ('roman-1061-persistence-lag8-template-maps') publish the same product at the eighth successor (pooled primary mean A02 +36 +/- 43 nJy, not detected under the frozen rule; median stack 2.3 nJy), and state lag>=9 out of scope. The program 1061 bracket measurement ('roman-1061-persistence-latent-measurement', PR1418) publishes forced-aperture brackets at lags 1-3; it publishes no two-dimensional lag-9 template map and no lag-9 amplitude per detector or per filter. The deep-fields lag-4..9 template maps (muse_lag4mapsdeep) cover programs 1049/1084 at lag>=4 (1062 contributes no pair), and the Kepler lag-4 maps cover program 1087 only. A grep of all muse_*persist* and muse_*lag* folders before this task found no lag-9 map product for program 1061, so this entry is the lag-9 map product for 1061 Sample A: the same frozen stacking method carried to the ninth following exposure in the five separated quadruples that pass the frozen pair rule at lag 9, with PR1575 lag-1 templates and the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 templates quoted as references and not re-stamped.

The main figure shows the pooled lag-9 primary mean and median templates and the null-population and bright maps; the detector figure shows per-detector amplitudes at lag 9. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-9 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Same filter, separated pointing only: lag 9 = tenth consecutive exposure after the predecessor, for the five Sample A quadruples that pass the frozen pair rule at lag 9 (A0 F213, A2 F062, A4 F106, A6 F158, A8 F146 — the first quad in each filter block; equal exptime within a quad, 192.91069 s for F213/F106/F158, 224.53539 s for F062, 151.79858 s for F146). Header audit (pair_audit.csv): 5 of the 10 quadruples pass the frozen rule at lag 9 (same filter, equal exptime within 2 percent, cumulative shift from the predecessor over 60 arcsec, every step gap under 15 min); the other five reach the first exposure of the next filter block by the tenth position (A1, A3, A5, A7) or a GRISM exposure after an about 11.9-day gap (A9) and are excluded by design, with no cross-filter successor substituted. Lag-9 cumulative shifts are 205 arcsec (A0/A4/A6/A8) or 459 arcsec (A2) at 28.0-37.9 min from the predecessor. Targets are exactly the PR1575 lag-1 target rows in the five passing quadruples (isolated predecessors, lag-1 contamination excluded; primary saturated AB16-18, bright saturated AB<16, null unsaturated AB19-21), carried to lag 9 and additionally excluded only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-9 catalogue, within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 or lag-8 catalogue; within 3 px), in each case passing the PR920 flux test (aper04 over 0.005 times predecessor kron and over 10 times its error). This removes 9 of 1048 target rows (3 at the lag-9 successor catalogue, 6 in an intervening catalogue; the two flags may overlap). No target was selected on its lag-9 pixels. Cross-filter Sample B, lags 1-8 and lag>=10 are out of scope.
- **Stamps and stacks (identical to PR1575).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-9 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15 valid centre stamps, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid stamps: valid centre stamps n=797 (primary 158, bright 197, null 442) from 1039 kept rows at 30 successor detector-images.
- **Pooled lag-9 template (saturated AB16-18).** Mean stack (n=158): A02 3 +/- 19 nJy (normalised 3.76e-05), A04 50 nJy, peak 3.1 nJy/pixel, control-stack A02 17.8 nJy; not a detection under the frozen rule (a limit). Median stack A02 5.0 nJy, paired per-target median 2.1 nJy. Radial profile (mean stack, nJy/pixel): -0.1 (0-1 px), 0.4 (1-2 px), 0.6 (2-3 px), 2.1 (3-5 px), 0.9 (5-8 px), -0.3 (8-12 px), -3.5 (12-20 px).
- **Per-filter amplitudes (primary, pooled over detectors).** Lag-9 mean stack: f062 68 +/- 52 nJy (n=37, detected=False), f106 -10 +/- 8 nJy (n=40, detected=False), f146 12 +/- 6 nJy (n=43, detected=False), f158 -40 +/- 47 nJy (n=27, detected=False), f213 -91 nJy, unmeasured (n=11, below the frozen n>=15 threshold). Lag-9 median stack: f062 3 nJy, f106 2 nJy, f146 5 nJy, f158 6 nJy, f213 unmeasured (below threshold). Exposure times differ by filter (F146 151.79858 s, F213/F106/F158 192.91069 s, F062 224.53539 s) and each filter is sampled by only one passing quad in a single detector block (A0 F213 and A6 F158 in wfi01-06, A4 F106 in wfi07-12, A2 F062 and A8 F146 in wfi13-18), so filter and detector/quad are confounded by construction at this lag; reported as measured template amplitudes per filter, not as an exposure-time law.
- **AB sub-slices (mean stack, pooled).** Primary AB16-17: A02 -17 +/- 16 nJy (n=109, detected=False); AB17-18: A02 49 +/- 48 nJy (n=49, detected=False). Bright sub-slices: AB<15 A02 4 +/- 5 nJy (n=78, detected=False); AB15-16 A02 -138 +/- 104 nJy (n=119, detected=False).
- **Decay ratios.** Template-median ratio against the PR1575 lag-1 median template (overall primary median A02 57 nJy): lag9/lag1 0.09. Arithmetic template-median ratios against the quoted lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks (16.3, 7.5, 9.0, 4.6, 2.9, -1.3 and 2.3 nJy): lag9/lag2 0.30, lag9/lag3 0.66, lag9/lag4 0.55, lag9/lag5 1.07, lag9/lag6 1.70, lag9/lag7 -3.70, lag9/lag8 2.16 (lag-7 denominator negative, arithmetic sign plain). Paired per-target diagnostic (PR1575 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920): median per-target ratio lag9/lag1 0.02 (n=100); ratio of paired medians 0.03. The PR1418 bracket paired ratio at lag 2 is 0.296 (quoted prior); these map-form diagnostics are not the headline template amplitudes.
- **Per-detector and per-group coverage.** Lag 9: 0 of 2 measured pooled detectors pass the frozen mean-stack detection rule; 0 of 0 measured (filter,detector) primary groups detected of 29 defined. 1 of 63 measured groups pass the frozen rule in isolation (det_pooled wfi04 bright A02 29 +/- 8 nJy (n=23)); the pooled primary and pooled bright templates are not detected, so these isolated passes are tabulated and not claimed. wfi07-12 are sampled in only the single F106 quad A4 at lag 9, wfi01-06 in A0 (F213) and A6 (F158), and wfi13-18 in A2 (F062) and A8 (F146), so per-detector groups confound quad/date/filter (F106 per-detector groups rest on one quad); the spread is reported as measured amplitudes, not a hardware correction.
- **Bright slice (saturated AB<16, secondary).** Pooled mean A02 -83 +/- 56 nJy (median stack 2 nJy, n=197 valid). Secondary slice, never pooled into the primary.
- **Null population (unsaturated AB19-21).** Pooled mean A02 -4.3 +/- 4.2 nJy (median stack -0.8 nJy, n=442 valid). The null template shows no central template at lag 9 beyond the tabulated level, as at lags 1-8.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (lag>=4 levels: the PR1575 lag-1 pooled primary median template is 57 nJy, the lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 overall primary median stacks are 16.3, 7.5, 9.0, 4.6, 2.9, -1.3 and 2.3 nJy, so a lag-9 expectation is at or below the lag-8 level) were planted into the first three lag-9 successor detector-images and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the PR1575 images is of order 50 nJy, of the order of the plant levels themselves, so a single-stamp median ratio at these levels is noise-dominated by construction): stack ratio 0.97 passes the frozen [0.80, 1.25] band. Pooled median ratio 1.89; single-plant scatter 46.0 nJy (n=12). Supplementary bright set (same images): median ratio 1.01, stack ratio 1.00 (passes the original median band). The stack-level test measures whether the pipeline recovers lag>=4-level signals in aggregate; it does not imply single-stamp lag-9 fluxes are measurable individually.

## Inferred

A usable lag-9 latent template for program 1061 Sample A is the map in the main figure: pooled lag-9 mean/median primary A02 values 3 / 5.0 nJy for saturated AB16-18 predecessors, a factor 0.09 below the lag-1 median template in median-stack terms, with lag9/lag2 0.30, lag9/lag3 0.66, lag9/lag4 0.55, lag9/lag5 1.07, lag9/lag6 1.70, lag9/lag7 -3.70 and lag9/lag8 2.16 on the quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians (lag-7 denominator negative). For flagging latents in catalogue work on 1061, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the bracket measurement, rather than extrapolating a geometric decay per exposure where the measured per-lag steps need not be equal (elapsed times here are 28.0-37.9 min at lag 9, near-constant cadence within each quad). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the rotating-block confounding in pooled groups.

## Confidence

Confidence in the pooled lag-9 template rests on the same controls as PR1575 and the lag-2 to lag-8 maps: shifted-control stacks from the same images at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at earlier lags, and groups failing it are reported as limits. Lag-9 confidence is lower by construction than at lags 2-8: eight intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps and diagnostics tabulated). The decay ratios inherit the PR1575 lag-1 template uncertainty, the quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 uncertainties, and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=4 levels as tabulated; single-stamp lag-9 fluxes remain noise-dominated.

## Left out

- Lag-1/2/3/4/5/6/7/8 re-measurement (PR1575, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 templates quoted as references; PR1575 aperture scalars used only for the labelled paired decay diagnostic).
- Cross-filter (Sample B) template maps, lag>=10, same-pointing repeats as predecessor-successor separation, GRISM pairs: excluded by design.
- Predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within quads, exposure time confounded with filter).
- Per-(filter,detector) primary maps below the frozen n>=15 threshold (counts in the tables, amplitudes not claimed where unmeasured).
- The full target stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps are summarised in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-9 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether the lag-9 signal separates into a true ninth-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Cross-filter lag-9 template maps for the four Sample B transitions would put the PR1418 cross-filter brackets in map form at lag 9.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors at lag 9, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference (with quoted lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 medians), the planted recovery at lag>=4 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars and the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 median tables are read read-only from the published program 1061 lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
