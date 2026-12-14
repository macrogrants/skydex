---
id: roman-m13-1055-persistence-lag4-latent-template-maps
name: 'M13 (program 1055) lag-4 persistence latent template map from separated mosaic predecessors'
short_description: 'M13 1055 lag-4 latent template map, separated mosaics: pooled primary A02 -54 nJy (mean stack), median 6 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-4 persistence latent template map for the M13 field in program 1055 (F146, 66.41 s exposures), extending the frozen lag-1 stacking method of the published M13 lag-1 template maps, and the lag-2/lag-3 method, to the fourth successor of the same separated mosaic predecessors: 9 of the 10 predecessors pass the header audit at lag 4 (A_oct_8 (separation 0.30 arcsec, dt 363 s) excluded, stated), 2289 kept target rows after catalogue contamination exclusions, 720 valid primary centre stamps. The same-pointing stare runs are excluded by design, as at lags 1-3. The pooled lag-4 primary template (mean stack) has A02 -54 +/- 21 nJy (normalised -0.74e-4, A04 -267 nJy, peak -4.4 nJy/pixel, control-stack A02 73.3 nJy; not detected under the frozen rule (reported as a limit)); median-stack diagnostic A02 6 nJy (paired per-target median 5 nJy), against null-population (unsaturated AB19-21) pooled mean A02 -25.3 +/- 15.9 nJy and median-stack -3.2 nJy. Template-median decay ratio against the published lag-1 median template is 0.14 (overall, primary; lag-1 median-stack A02 43 nJy, mean stack 18 +/- 15 nJy); the paired per-target diagnostic gives median lag4/lag1 ratio 0.10 for targets with lag-1 paired A02 above 30 nJy (n=377). Per-block lag-4 primary median-stack A02: oct 7 nJy (n=397), nov 5 nJy (n=323). Frozen planted recovery at lag-4 levels (expected A02 10/20/40 nJy, n=24) gives stack ratio 1.04 (passes the frozen [0.80, 1.25] band; pooled median ratio 0.85, single-plant scatter 28.6 nJy), and a supplementary bright set recovers with median ratio 0.99 and stack ratio 1.01.'
claim_type: measurement
status: candidate
kind: m13-1055-persistence-lag4-latent-template-maps
batch_count: 2289
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-4 template amplitudes pooled over the two blocks - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig3_radial.png
    label: 'Pooled lag-4 radial profile - primary signal, null-population signal and primary control stack, with the quoted published lag-1 primary mean profile (grey dashed).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig1_maps.png
  figure_caption: 'Lag-4 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055, separated mosaic predecessors only. Left to right - lag-4 pooled primary mean stack (headline), lag-4 pooled primary median stack, lag-4 null-population mean stack, and the largest measured per-detector primary median map. Common colour scale in nJy per pixel, set by the pooled primary median map; the mean-stack panels saturate under single-stamp outliers in this crowded field.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 1055 F146 separated-mosaic lag-4 latent template map
summary_rows:
- label: 'Searched'
  value: '2289 kept target rows (900 primary, 1389 null) from 2333 predecessor targets in 9 of 10 separated pairs; saturated AB16-18 primary plus unsaturated AB19-21 null population'
  dim: 'Same-pointing stare runs excluded by design; the failing predecessor (A_oct_8 (separation 0.30 arcsec, dt 363 s)) excluded at lag 4, stated gap'
- label: 'Pooled lag-4 primary template (mean stack)'
  value: 'A02 -54 +/- 21 nJy, normalised -0.74e-4; A04 -267 nJy; peak -4.4 nJy/pixel'
  dim: 'n=720 valid primary centre stamps; control-stack A02 73.3 nJy; not detected under the frozen rule (reported as a limit)'
- label: 'Decay against lag 1 (published M13 lag-1 median template, quoted)'
  value: 'template-median lag4/lag1 0.14; paired lag4/lag1 0.10 (lag-1 paired A02 over 30 nJy, n=377)'
  dim: 'against the published M13 lag-1 median template (overall primary median-stack A02 43 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy'
- label: 'Null population (unsaturated AB19-21)'
  value: 'mean A02 -25.3 +/- 15.9 nJy (median -3.2, n=1132 valid)'
  dim: 'Null template measured with the identical stamp pipeline at lag 4'
- label: 'Per-detector and per-group coverage'
  value: '0 of 18 measured pooled detectors pass the frozen mean-stack detection rule; 0 of 28 measured (block, detector) primary groups pass'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery at lag-4 levels'
  value: 'frozen stack ratio 1.04 (passes band [0.80, 1.25]), median 0.85; bright median 0.99, stack 1.01'
  dim: 'n=24 frozen plants at expected A02 10/20/40 nJy (first lag-4 image per block) plus 8 bright supplementary; single-stamp scatter 29 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13, F146); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published M13 lag-1 template-map target list for the same predecessors (read-only); lag-4 successors are the fourth exposures in the same separated sequences.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-4 template A02 -54 nJy pooled (mean stack); null population at the tabulated level'
reproduce:
  command: 'sh findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-4 successor pixel stamp was read'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/00_audit_pairs.py
    label: 'Separated-pair header audit lags 1-9 (lag 4 measured; oct A_oct_8 fails separation at lag 4); lags 1-3 reproduce PR1419 pairs exactly'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/01_select.py
    label: 'Target selection: published M13 lag-1 map target rows carried to lag-4 successors with catalogue contamination exclusions (intervening lags 1-3)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, lag 4)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/stamps_lib.py
    label: 'Frozen 41 by 41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule (lag 4)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table (lag 4)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/03d_decay.py
    label: 'Lag-4 decay ratios: template-median ratio against the published lag-1 maps and paired per-target diagnostic'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/04_planted.py
    label: 'Planted latent recovery at lag-4 levels (10/20/40 nJy frozen set) plus supplementary bright set'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/05_fig.py
    label: 'Figure script (lag-4 template maps, per-detector amplitudes, radial profile with quoted lag-1 profile)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published M13 lag-1 template maps)'
  - path: findings/code/roman-m13-1055-persistence-lag4-latent-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (pattern copied from the published M13 bracket measurement)'
  - path: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig1_maps.png
    label: 'Lag-4 template maps: pooled primary mean stack (headline), pooled primary median stack, null-population mean stack and the largest measured per-detector primary median map'
  - path: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-4 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors'
  - path: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/fig3_radial.png
    label: 'Pooled lag-4 radial profiles (primary signal, null signal, primary control stack) with the quoted published lag-1 primary mean profile'
  - path: findings/assets/roman-m13-1055-persistence-lag4-latent-template-maps/tables.txt
    label: 'All tables (pair audit, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, target counts, planted recovery)'
---

## Evidence

The published M13 lag-1 template maps (`roman-m13-1055-persistence-latent-template-maps`) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and block, from the ten separated mosaic predecessors inside the F146 stare series, and explicitly leave lag 2 and beyond unmeasured in the headline maps. The M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-2 and lag-3 latent fluxes only as forced aperture bracket medians (saturated diff-of-medians lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14); it publishes no two-dimensional template map at any lag and no lag-4 value at all. The M13 lag-2/lag-3 map task (in progress on disk at freeze time, with no final template tables) states lag>=4 out of its scope; the lag4mapsdeep task (lags 4-9) covers programs 1049/1062/1084 only and the parallel lag4mapskep task covers Kepler tile 1087 only. A grep of skydex_repo/findings before this task found no lag-4 template-map product anywhere. This entry is therefore the M13 lag-4 map product: the same frozen stacking method carried to the fourth successor in the same separated sequences, with the lag4mapsdeep horizon criteria (every step gap under 15 min, elapsed dt under 90 min, intervening-catalogue exclusions over all intervening lags 1-3) and PR1419 aperture decay values and the published lag-1 templates quoted as priors and references, not refitted as the headline. The main figure shows the pooled lag-4 primary mean and median templates, the null-population map, and the largest measured per-detector median map. The detector figure shows per-detector amplitudes at lag 4, and the radial figure shows the pooled lag-4 profile against the quoted published lag-1 primary profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-4 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive F146 exposures in each separated sequence: the fourth successor of the nine predecessors passing the audit (same filter, equal 66.41 s exposure, cumulative separation over 10 arcsec, every step gap under 15 min, elapsed dt under 90 min; lag-4 separations 19.0-290.2 arcsec, dt 350-432 s). The tenth predecessor (A_oct_8 (separation 0.30 arcsec, dt 363 s)) fails at lag 4 and contributes no template, stated as a coverage gap. Lags 5-9 pass the same header criteria for 9/10, 9/10, 8/10, 8/10 and 8/10 predecessors respectively and are NOT measured here (frozen horizon limit, stated). The same-pointing stare runs themselves are excluded by design, as in the lag-1 maps: a latent there sits under its own star. Predecessor targets are exactly the published lag-1 map rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21; 2333 rows), carried to lag 4 and additionally excluded at lag 4 only by catalogue tests frozen in advance: a lag-4 successor-catalogue source at the pixel (within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2 or lag-3 catalogue, within 3 px), PR920/PR1419 thresholds. This removes 44 of 2333 target rows. No target was selected on its lag-4 pixels.
- **Stamps and stacks (identical to the lag-1 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-4 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics (the working estimator in this crowded field at lag 1); A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps at lag 4: 720 primary, 1132 null, from 2289 kept target rows.
- **Pooled lag-4 template.** Mean stack (n=720): A02 -54 +/- 21 nJy (normalised -0.74e-4), A04 -267 nJy, peak -4.4 nJy/pixel, control-stack A02 73.3 nJy; not detected under the frozen rule (reported as a limit). Median stack A02 6 nJy, paired per-target median 5 nJy. Per-block primary median-stack A02: oct 7 nJy (n=397), nov 5 nJy (n=323). Radial profile (mean stack, nJy/pixel): -6.6 (0-1 px), -5.9 (1-2 px), -6.9 (2-3 px), -4.5 (3-5 px), -1.9 (5-8 px), -0.4 (8-12 px), -1.5 (12-20 px).
- **Decay against lag 1 (diagnostic).** Template-median ratio lag4/lag1 0.14 (overall primary; published lag-1 median-stack A02 43 nJy, mean stack 18 +/- 15 nJy quoted, not refitted). Paired per-target diagnostic (published lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy): median per-target ratio lag4/lag1 0.10 (n=377); ratio of paired medians 0.14. These sit below the PR1419 bracket ladder (lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14) as a further decay step; they are diagnostics, not the headline template amplitude.
- **Per-detector and per-group coverage.** Lag 4: 0 of 18 measured pooled detectors pass the frozen detection rule; 0 of 28 measured (block, detector) primary groups pass. Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at lag 4: pooled mean A02 -25.3 +/- 15.9 nJy, median-stack -3.2 nJy (n=1132 valid). The null template shows no central template beyond the tabulated level, as at lags 1-3.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag-4 level set kept identical to the lag-2/lag-3 and deep-field tasks for comparability; the PR1419 ladder puts the lag-4 expectation at or below the few-nJy lag-3 level) were planted into the first lag-4 successor image of each block (12 per image, 24 total) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the crowded 66 s images is tens of nJy at lag 1): stack ratio 1.04 (passes the frozen [0.80, 1.25] band). Per-block stack ratios: nov stack 0.86 (n=12), oct stack 1.21 (n=12). Pooled median ratio 0.85; single-plant scatter 28.6 nJy. Supplementary bright set (same images): median ratio 0.99, stack ratio 1.01 (passes the original median band). The stack-level test measures whether the pipeline recovers lag-4-level signals in aggregate; it does not imply single-stamp lag-4 fluxes are measurable individually.

## Inferred

A usable lag-4 latent template for M13 is the map in the main figure: pooled lag-4 mean/median A02 values -54 / 6 nJy for saturated AB16-18 predecessors, a factor 0.14 below the published lag-1 median template on the template-median diagnostic, with radial profile -6.6 (0-1 px), -5.9 (1-2 px), -6.9 (2-3 px), -4.5 (3-5 px), -1.9 (5-8 px), -0.4 (8-12 px), -1.5 (12-20 px). For flagging latents in catalogue work in this field, use this per-lag template scaled by predecessor saturation and brightness as in the bracket decay law, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed gaps differ by block: oct lag-4 dt 350-376 s vs nov 382-432 s). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the block/elapsed-time confounding in pooled groups (as at lag 1).

## Confidence

Confidence in the pooled lag-4 template rests on the same controls as the lag-1 maps: shifted-control stacks from the same images near zero at the tabulated level, a null population at the tabulated level, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-4 confidence is lower by construction than at lags 1-3: three intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n in this crowded field (median maps shown); the decay ratios inherit the published lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag-4 levels as tabulated; single-stamp lag-4 fluxes remain noise-dominated.

## Left out

- Lag-1, lag-2 and lag-3 re-measurement (published lag-1 templates quoted as the reference and used only for the labelled paired decay diagnostic; lag-2/lag-3 template tables did not exist on disk at freeze time, so PR1419 bracket ratios are quoted instead).
- The failing predecessor at lag 4 (A_oct_8 (separation 0.30 arcsec, dt 363 s); header audit separation under 1 arcsec, stated gap, not pooled over), and lags 5-9 although they pass the header audit for 8-9 of 10 predecessors (frozen horizon limit).
- Lag 10 and beyond; cross-filter predecessor/successor pairs; same-pointing stare templates (excluded by design, stated in the Evidence); predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each block, different across blocks).
- The full target stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated in this crowded field; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-4 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether the lag-4 signal separates into a true fourth-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Lags 5-9 template maps for the same ten predecessors (header audit passes 8-9 of 10) would extend this ladder, as the deep-field lag-4..9 task does for its fields.

## Reproduce

The attached code bundle contains the dated frozen rules, the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag-4 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images and Level-4 catalogue columns are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published M13 lag-1 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
