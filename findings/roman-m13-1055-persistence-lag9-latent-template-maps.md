---
id: roman-m13-1055-persistence-lag9-latent-template-maps
name: 'M13 (program 1055) lag-9 persistence latent template map from separated mosaic predecessors'
short_description: 'M13 1055 lag-9 latent template map, separated mosaics: pooled primary A02 -40 nJy (mean stack), median 2 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-9 persistence latent template map for the M13 field in program 1055 (F146, 66.41 s exposures), extending the frozen lag-1 stacking method of the published M13 lag-1 template maps, and the lag-2/lag-3 method, to the ninth successor of the same separated mosaic predecessors: 8 of the 10 predecessors pass the header audit at lag 9 (A_oct_4 (separation 0.10 arcsec, dt 831 s), A_oct_8 (separation 0.27 arcsec, dt 808 s) excluded, stated), 1955 kept target rows after catalogue contamination exclusions, 610 valid primary centre stamps. The same-pointing stare runs are excluded by design, as at lags 1-8. The pooled lag-9 primary template (mean stack) has A02 -40 +/- 18 nJy (normalised -0.57e-4, A04 -144 nJy, peak -2.7 nJy/pixel, control-stack A02 55.7 nJy; not detected under the frozen rule (reported as a limit)); median-stack diagnostic A02 2 nJy (paired per-target median 3 nJy), against null-population (unsaturated AB19-21) pooled mean A02 -39.9 +/- 28.0 nJy and median-stack -2.9 nJy. Template-median decay ratio against the published lag-1 median template is 0.05 (overall, primary; lag-1 median-stack A02 43 nJy, mean stack 18 +/- 15 nJy); the paired per-target diagnostic gives median lag9/lag1 ratio 0.10 for targets with lag-1 paired A02 above 30 nJy (n=304). Per-block lag-9 primary median-stack A02: oct 2 nJy (n=285), nov 3 nJy (n=325). Frozen planted recovery at lag-9 levels (expected A02 10/20/40 nJy, n=12 plants as run (nov)) gives stack ratio 1.13 (passes the frozen [0.80, 1.25] band; pooled median ratio 0.81, single-plant scatter 48.0 nJy), and a supplementary bright set recovers with median ratio 1.37 and stack ratio 1.16.'
claim_type: measurement
status: candidate
kind: m13-1055-persistence-lag9-latent-template-maps
batch_count: 1955
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-9 template amplitudes pooled over the two blocks - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig3_radial.png
    label: 'Pooled lag-9 radial profile - primary signal, null-population signal and primary control stack, with the quoted published lag-1 primary mean profile (grey dashed).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig1_maps.png
  figure_caption: 'Lag-9 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055, separated mosaic predecessors only. Left to right - lag-9 pooled primary mean stack (headline), lag-9 pooled primary median stack, lag-9 null-population mean stack, and the largest measured per-detector primary median map. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 1055 F146 separated-mosaic lag-9 latent template map
summary_rows:
- label: 'Searched'
  value: '1955 kept target rows (766 primary, 1189 null) from 2030 predecessor targets in 8 of 10 separated pairs; saturated AB16-18 primary plus unsaturated AB19-21 null population'
  dim: 'Same-pointing stare runs excluded by design; the failing predecessors (A_oct_4 (separation 0.10 arcsec, dt 831 s), A_oct_8 (separation 0.27 arcsec, dt 808 s)) excluded at lag 9, stated gaps'
- label: 'Pooled lag-9 primary template (mean stack)'
  value: 'A02 -40 +/- 18 nJy, normalised -0.57e-4; A04 -144 nJy; peak -2.7 nJy/pixel'
  dim: 'n=610 valid primary centre stamps; control-stack A02 55.7 nJy; not detected under the frozen rule (reported as a limit)'
- label: 'Decay against lag 1 (published M13 lag-1 median template, quoted)'
  value: 'template-median lag9/lag1 0.05; paired lag9/lag1 0.10 (lag-1 paired A02 over 30 nJy, n=304)'
  dim: 'against the published M13 lag-1 median template (overall primary median-stack A02 43 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy'
- label: 'Null population (unsaturated AB19-21)'
  value: 'mean A02 -39.9 +/- 28.0 nJy (median -2.9, n=964 valid)'
  dim: 'Null template measured with the identical stamp pipeline at lag 9'
- label: 'Per-detector and per-group coverage'
  value: '0 of 18 measured pooled detectors pass the frozen mean-stack detection rule; 0 of 26 measured (block, detector) primary groups pass'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery at lag-9 levels'
  value: 'frozen stack ratio 1.13 (passes band [0.80, 1.25]), median 0.81; bright median 1.37, stack 1.16'
  dim: 'n=12 frozen plants at expected A02 10/20/40 nJy (nov first lag-9 image only as run; oct yielded no valid source) plus 4 bright supplementary; single-stamp scatter 48 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13, F146); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published M13 lag-1 template-map target list for the same predecessors (read-only); lag-9 successors are the ninth exposures in the same separated sequences.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-9 template A02 -40 nJy pooled (mean stack); null population at the tabulated level'
reproduce:
  command: 'sh findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-9 successor pixel stamp was read'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/00_audit_pairs.py
    label: 'Separated-pair header audit lags 1-10 (lag 9 measured; oct A_oct_4 and A_oct_8 fail separation at lag 9; lag 10 audited, not measured); lags 1-3 reproduce PR1419 pairs exactly'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/01_select.py
    label: 'Target selection: published M13 lag-1 map target rows carried to lag-9 successors with catalogue contamination exclusions (intervening lags 1-8)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, lag 9)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/stamps_lib.py
    label: 'Frozen 41 by 41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule (lag 9)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table (lag 9)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/03d_decay.py
    label: 'Lag-9 decay ratios: template-median ratio against the published lag-1 maps and paired per-target diagnostic'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/04_planted.py
    label: 'Planted latent recovery at lag-9 levels (10/20/40 nJy frozen set) plus supplementary bright set'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/05_fig.py
    label: 'Figure script (lag-9 template maps, per-detector amplitudes, radial profile with quoted lag-1 profile)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published M13 lag-1 template maps)'
  - path: findings/code/roman-m13-1055-persistence-lag9-latent-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (pattern copied from the published M13 bracket measurement)'
  - path: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig1_maps.png
    label: 'Lag-8 template maps: pooled primary mean stack (headline), pooled primary median stack, null-population mean stack and the largest measured per-detector primary median map'
  - path: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-9 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors'
  - path: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/fig3_radial.png
    label: 'Pooled lag-9 radial profiles (primary signal, null signal, primary control stack) with the quoted published lag-1 primary mean profile'
  - path: findings/assets/roman-m13-1055-persistence-lag9-latent-template-maps/tables.txt
    label: 'All tables (pair audit, mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, target counts, planted recovery)'
---

## Evidence

The published M13 lag-1 template maps (`roman-m13-1055-persistence-latent-template-maps`) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and block, from the ten separated mosaic predecessors inside the F146 stare series, and explicitly leave lag 2 and beyond unmeasured in the headline maps. The published M13 lag-2/lag-3 template maps (`roman-m13-1055-persistence-lag2-lag3-template-maps`, batch PR1591) carry the same frozen stacking to lags 2 and 3 on the same predecessors (pooled primary median-stack A02 14.4 nJy at lag 2 and 6.0 nJy at lag 3) and state lag 4 and beyond out of scope. The published M13 lag-4 template maps (`roman-m13-1055-persistence-lag4-latent-template-maps`, batch PR1594) measure lag 4 only on the same predecessors (pooled primary mean-stack A02 -53.6 +/- 21.3 nJy, not detected; median-stack diagnostic +6.0 nJy; template-median lag4/lag1 ratio 0.14) and state lags 5-9 not measured. The M13 lag-5 task (`roman-m13-1055-persistence-lag5-latent-template-maps`) measures lag 5 only on the same predecessors (pooled primary mean-stack A02 -70.2 +/- 34.6 nJy, not detected; median-stack diagnostic +1.1 nJy; 0 of 107 measured groups detected) and states lags 6-9 not measured. The M13 lag-6 task (`roman-m13-1055-persistence-lag6-latent-template-maps`, batched PR1606) measures lag 6 only on the same predecessors (pooled primary mean-stack A02 -40.9 +/- 16.9 nJy, not detected; median-stack diagnostic +2.8 nJy; template-median lag6/lag1 ratio 0.07; 0 of 107 measured groups detected; planted stack ratio 0.943 PASS) and states lags 7-9 not measured. The M13 lag-7 task (`roman-m13-1055-persistence-lag7-latent-template-maps`) measures lag 7 only on the same predecessors, its header audit passes 8 of 10 at lag 7 (A_oct_4 and A_oct_8 fail separation) and states lags 8-9 not measured (pooled primary mean-stack A02 -6.9 +/- 15.1 nJy, not detected; median-stack diagnostic +1.7 nJy; 0 of 103 measured groups detected; planted stack ratio 1.191 PASS, nov-only as run). The M13 lag-8 task (`roman-m13-1055-persistence-lag8-latent-template-maps`) measures lag 8 only on the same predecessors (pooled primary mean-stack A02 -23.5 +/- 15.5 nJy, not detected; median-stack diagnostic +2.5 nJy; template-median lag8/lag1 ratio 0.06; 0 of 103 measured groups detected; planted stack ratio 0.941 PASS, nov-only as run) and states lag 9 not measured. The M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-2 and lag-3 latent fluxes only as forced aperture bracket medians (saturated diff-of-medians lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14); it publishes no two-dimensional template map at any lag and no lag-4, lag-5, lag-6, lag-7, lag-8 or lag-9 value. The lag4mapsdeep task (lags 4-9) covers programs 1049/1062/1084 only and the parallel lag4mapskep and lag5mapskep tasks cover Kepler tile 1087 only. A grep of skydex_repo/findings before this task found no lag-9 template-map product anywhere, and no M13 lag-9 product. This entry is therefore the M13 lag-9 map product: the same frozen stacking method carried to the ninth successor in the same separated sequences, with the lag4mapsdeep horizon criteria (every step gap under 15 min, elapsed dt under 90 min, intervening-catalogue exclusions over all intervening lags 1-8) and PR1419 aperture decay values, the published lag-1 templates and the published lag-2/lag-3 template medians, lag-4, lag-5, lag-6, lag-7 and lag-8 values quoted as priors and references, not refitted as the headline. The main figure shows the pooled lag-9 primary mean and median templates, the null-population map, and the largest measured per-detector median map. The detector figure shows per-detector amplitudes at lag 9, and the radial figure shows the pooled lag-9 profile against the quoted published lag-1 primary profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-9 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive F146 exposures in each separated sequence: the ninth successor of the eight predecessors passing the audit (same filter, equal 66.41 s exposure, cumulative separation over 10 arcsec, every step gap under 15 min, elapsed dt under 90 min; lag-9 separations 19.0-290.2 arcsec, dt 792-884 s). The other two predecessors (A_oct_4 (separation 0.10 arcsec, dt 831 s), A_oct_8 (separation 0.27 arcsec, dt 808 s)) fail at lag 9 and contribute no template, stated as coverage gaps. Lag 10 is included in the header audit (lags 1-10 in the tables) and is NOT measured here (frozen horizon limit, stated). The same-pointing stare runs themselves are excluded by design, as in the lag-1 maps: a latent there sits under its own star. Predecessor targets are exactly the published lag-1 map rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21; 2030 rows), carried to lag 9 and additionally excluded at lag 9 only by catalogue tests frozen in advance: a lag-9 successor-catalogue source at the pixel (within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 or lag-8 catalogue, within 3 px), PR920/PR1419 thresholds. This removes 75 of 2030 target rows. No target was selected on its lag-9 pixels.
- **Stamps and stacks (identical to the lag-1 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-9 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics (the working estimator in this crowded field at lag 1); A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps at lag 9: 610 primary, 964 null, from 1955 kept target rows.
- **Pooled lag-9 template.** Mean stack (n=610): A02 -40 +/- 18 nJy (normalised -0.57e-4), A04 -144 nJy, peak -2.7 nJy/pixel, control-stack A02 55.7 nJy; not detected under the frozen rule (reported as a limit). Median stack A02 2 nJy, paired per-target median 3 nJy. Per-block primary median-stack A02: oct 2 nJy (n=285), nov 3 nJy (n=325). Radial profile (mean stack, nJy/pixel): -3.2 (0-1 px), -4.6 (1-2 px), -4.6 (2-3 px), -1.1 (3-5 px), 1.3 (5-8 px), 1.0 (8-12 px), 0.9 (12-20 px).
- **Decay against lag 1 (diagnostic).** Template-median ratio lag9/lag1 0.05 (overall primary; published lag-1 median-stack A02 43 nJy, mean stack 18 +/- 15 nJy quoted, not refitted). Paired per-target diagnostic (published lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy): median per-target ratio lag9/lag1 0.10 (n=304); ratio of paired medians 0.10. These sit below the PR1419 bracket ladder (lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14) as a further decay step; they are diagnostics, not the headline template amplitude.
- **Per-detector and per-group coverage.** Lag 9: 0 of 18 measured pooled detectors pass the frozen detection rule; 0 of 26 measured (block, detector) primary groups pass. Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at lag 9: pooled mean A02 -39.9 +/- 28.0 nJy, median-stack -2.9 nJy (n=964 valid). The null template shows no central template beyond the tabulated level, as at lags 1-8.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag-9 level set kept identical to the lag-2/lag-3, lag-4, lag-5, lag-6, lag-7, lag-8 and deep-field tasks for comparability; the PR1419 ladder puts the lag-9 expectation at or below the few-nJy lag-3/lag-4 level (published lag-5 median 1.1 nJy, lag-6 median 2.8 nJy, lag-7 median 1.7 nJy, lag-8 median 2.5 nJy)) were planted into the first lag-9 successor image of each block (12 per image planned, 24 total planned) and recovered with the stamp pipeline; as run, the executed frozen set is the 12 nov plants only; the oct block is untested by the planted recovery because the oct image yielded no valid source stamp under the frozen top-60 rule. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the crowded 66 s images is tens of nJy at lag 1): stack ratio 1.13 (passes the frozen [0.80, 1.25] band). Per-block stack ratios: nov stack 1.13 (n=12). Pooled median ratio 0.81; single-plant scatter 48.0 nJy. Supplementary bright set (same images as run): median ratio 1.37, stack ratio 1.16 (fails the original median band). The stack-level test measures whether the pipeline recovers lag-9-level signals in aggregate; it does not imply single-stamp lag-9 fluxes are measurable individually.

## Inferred

A usable lag-9 latent template for M13 is the map in the main figure: pooled lag-9 mean/median A02 values -40 / 2 nJy for saturated AB16-18 predecessors, a factor 0.05 below the published lag-1 median template on the template-median diagnostic, with radial profile -3.2 (0-1 px), -4.6 (1-2 px), -4.6 (2-3 px), -1.1 (3-5 px), 1.3 (5-8 px), 1.0 (8-12 px), 0.9 (12-20 px). For flagging latents in catalogue work in this field, use this per-lag template scaled by predecessor saturation and brightness as in the bracket decay law, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed gaps differ by block: oct lag-9 dt 796-818 s vs nov 792-884 s). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the block/elapsed-time confounding in pooled groups (as at lag 1).

## Confidence

Confidence in the pooled lag-9 template rests on the same controls as the lag-1 maps: shifted-control stacks from the same images tabulated per group (pooled control-stack A02 55.7 nJy, so the mean stack is control/outlier-sensitive as at lags 1-8), a null population at the tabulated level, and median and paired diagnostics near zero at the quoted values; the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-9 confidence is lower by construction than at lags 1-8: eight intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n in this crowded field (median maps shown); the decay ratios inherit the published lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test (nov block only as run, n=12) bounds aggregate bias at lag-9 levels as tabulated; single-stamp lag-9 fluxes remain noise-dominated.

## Left out

- Lag-1, lag-2, lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 re-measurement (published lag-1 templates quoted as the reference and used only for the labelled paired decay diagnostic; published lag-2/lag-3 template medians, the lag-4 values, the lag-5 values, the lag-6 values, the lag-7 values and the lag-8 values from their final tables quoted as priors).
- The failing predecessors at lag 9 (A_oct_4 (separation 0.10 arcsec, dt 831 s), A_oct_8 (separation 0.27 arcsec, dt 808 s); header audit separations under 1 arcsec, stated gaps, not pooled over), and lag 10 although it is included in the header audit (lags 1-10; frozen horizon limit).
- Lag 11 and beyond; cross-filter predecessor/successor pairs; same-pointing stare templates (excluded by design, stated in the Evidence); predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each block, different across blocks).
- The full target stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated in this crowded field; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-9 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether the lag-9 signal separates into a true ninth-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Lag 10 template maps for the same ten predecessors (header audit lags 1-10 in the bundle) would extend this ladder, as the deep-field lag-4..9 task does for its fields.

## Reproduce

The attached code bundle contains the dated frozen rules, the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag-9 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images and Level-4 catalogue columns are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published M13 lag-1 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
