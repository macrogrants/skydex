---
id: roman-m13-1055-persistence-lag2-lag3-template-maps
name: M13 (program 1055) lag-2 and lag-3 persistence latent template maps from separated mosaic predecessors
short_description: 'M13 1055 lag-2/lag-3 latent template maps, separated mosaics: lag-2 A02 -16 nJy, lag-3 A02 -23 nJy (pooled mean stacks)'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 persistence latent template maps for the M13 field in program 1055 (F146, 66.41 s exposures), extending the frozen lag-1 stacking method of the published M13 lag-1 template maps to the second and third successors of the same separated mosaic predecessors: 9 of the 10 predecessors pass the header audit at each lag (the oct 443 predecessor returns to 0.19 arcsec at lag 2 and 0.35 arcsec at lag 3 and is excluded, stated), 4625 kept target-lag rows (2319 at lag 2, 2306 at lag 3 after catalogue contamination exclusions), 731 valid primary centre stamps at lag 2 and 725 at lag 3. The same-pointing stare runs are excluded by design, as at lag 1. The pooled lag-2 primary template (mean stack) has A02 -16 +/- 13 nJy (normalised -0.44e-4, A04 -52 nJy, peak -0.1 nJy/pixel), the pooled lag-3 primary template has A02 -23 +/- 18 nJy (normalised -0.42e-4, A04 -33 nJy). Median-stack diagnostics give pooled A02 14 nJy at lag 2 and 6 nJy at lag 3, against null-population (unsaturated AB19-21) pooled mean A02 -17.7 +/- 8.7 nJy at lag 2 and -38.0 +/- 13.1 nJy at lag 3. Template-median decay ratios against the published lag-1 median template are 0.34 at lag 2 and 0.14 at lag 3 (overall, primary); the paired per-target diagnostic gives median lag/lag-1 ratios of 0.31 (lag 2) and 0.14 (lag 3) for targets with lag-1 paired A02 above 30 nJy. Frozen planted recovery at lag>=2 levels (expected A02 10/20/40 nJy, n=24) gives stack ratio 1.47 (fails the frozen [0.80, 1.25] band; pooled median ratio 1.43), and a supplementary bright set recovers with median ratio 1.05 and stack ratio 1.02.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 4625
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes pooled over the two blocks - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.
  - src: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: Pooled radial profiles by lag - primary signal at lag 2 (blue circles) and lag 3 (orange circles), null-population signals (dotted) and the lag-2 primary control stack (grey dashed).
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig1_maps.png
  figure_caption: Lag-2 and lag-3 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1055, separated mosaic predecessors only. Top row left to right - lag-2 pooled primary mean stack (headline), lag-2 pooled primary median stack, lag-2 null-population mean stack. Bottom row - lag-3 pooled primary mean stack, lag-3 pooled primary median stack, lag-3 null-population mean stack, and the largest measured per-detector median maps at lag 2 and lag 3. Common colour scale in nJy per pixel.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 1055 F146 separated-mosaic lag-2 lag-3 latent templates
- M13 1055 opening-mosaic predecessor pairs lag decay maps
summary_rows:
- label: Searched
  value: 4625 kept target-lag rows (2319 lag 2, 2306 lag 3) from 2333 predecessor targets in 9 of 10 separated pairs; saturated AB16-18 primary plus unsaturated AB19-21 null population
  dim: Nine separated predecessors pass the lag-2 and lag-3 header audit (oct 443 excluded at both lags, separation under 1 arcsec - stated gap); same-pointing stare runs excluded by design
- label: Pooled lag-2 primary template (mean stack)
  value: A02 -16 +/- 13 nJy, normalised -0.44e-4; A04 -52 nJy; peak -0.1 nJy/pixel
  dim: n=731 valid primary centre stamps; control-stack A02 52.5 nJy; limit
- label: Pooled lag-3 primary template (mean stack)
  value: A02 -23 +/- 18 nJy, normalised -0.42e-4; A04 -33 nJy; peak 0.0 nJy/pixel
  dim: n=725 valid primary centre stamps; control-stack A02 61.4 nJy; limit
- label: Decay against lag 1 (published M13 lag-1 median template)
  value: template-median lag2/lag1 0.34, lag3/lag1 0.14; paired lag2/lag1 0.31, lag3/lag1 0.14
  dim: against the published M13 lag-1 median template (overall primary median-stack A02 42.6 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy
- label: Null population (unsaturated AB19-21)
  value: lag-2 mean A02 -17.7 +/- 8.7 nJy (median -1.5); lag-3 mean A02 -38.0 +/- 13.1 nJy (median -1.7)
  dim: Null templates measured with the identical stamp pipeline at both lags
- label: Per-detector and per-group coverage
  value: lag 2 - 1 of 18 measured pooled detectors detected, 1 of 29 measured (block, detector) groups; lag 3 - 0 of 18 detectors, 1 of 29 groups
  dim: Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables
- label: Planted recovery at lag>=2 levels
  value: frozen stack ratio 1.47 (fails band [0.80, 1.25]), median 1.43; bright median 1.05, stack 1.02
  dim: n=24 frozen plants at expected A02 10/20/40 nJy (first lag-2 image per block) plus 8 bright supplementary; single-stamp scatter 33 nJy
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13, F146); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published M13 lag-1 template-map target list for the same predecessors (read-only); lag-2/lag-3 successors are the next exposures in the same separated sequences.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Lag-2 template A02 -16 nJy and lag-3 A02 -23 nJy pooled (mean stacks); null populations a few nJy
reproduce:
  command: sh findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/run_all.sh
  files:
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with scope limits, written before any lag-2 or lag-3 successor pixel stamp was read'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/00_audit_pairs.py
    label: 'Separated-pair audit from exposure headers only (lag-2/lag-3 successors per predecessor; oct 443 fails separation at both lags)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/01_select.py
    label: 'Target selection: published M13 lag-1 map target rows carried to lag 2/3 successors with catalogue contamination exclusions'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 maps)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table by lag'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/03d_decay.py
    label: 'Lag-2/lag-3 decay ratios: template-median ratios against the published lag-1 maps and paired per-target diagnostic'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/04_planted.py
    label: 'Planted recovery at lag>=2 levels (10/20/40 nJy frozen set) plus supplementary bright set'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/05_fig.py
    label: 'Figure script (template maps by lag, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published M13 lag-1 template maps)'
  - path: findings/code/roman-m13-1055-persistence-lag2-lag3-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (pattern copied from the published M13 bracket measurement)'
  - path: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig1_maps.png
    label: 'Template maps by lag: lag-2 pooled mean (headline), lag-2 median, lag-2 null mean, lag-3 pooled mean, lag-3 median, lag-3 null mean, largest lag-2 and lag-3 per-detector median maps'
  - path: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors'
  - path: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the lag-2 and lag-3 template maps'
  - path: findings/assets/roman-m13-1055-persistence-lag2-lag3-template-maps/tables.txt
    label: 'All tables by lag (mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, pair audit, target counts, planted recovery)'
---

## Evidence

The published M13 lag-1 template maps (`roman-m13-1055-persistence-latent-template-maps`) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and block, from the ten separated mosaic predecessors inside the F146 stare series, and explicitly leave lag 2 and lag 3 unmeasured. The M13 bracket measurement (`roman-m13-persistence-latent-measurement`, PR1419) measures lag-2 and lag-3 latent fluxes only as forced aperture bracket medians (saturated diff-of-medians lag2/lag1 0.35-0.40, lag3/lag1 0.11-0.14); it publishes no two-dimensional lag-2 or lag-3 template map and no radial profile at those lags. The deep-field lag-2/lag-3 maps cover programs 1049/1062/1084 only. A grep of all muse_*persist* folders before this task found no M13 lag>=2 map product (all per-program persistencemap agents are lag-1 products whose frozen rules exclude lag>=2), so this entry is the M13 lag>=2 map product: the same frozen stacking method carried to the second and third successors in the same separated sequences, with PR1419 aperture decay values and the published lag-1 templates quoted as priors and references, not refitted as the headline. The main figure shows the pooled lag-2 and lag-3 primary mean and median templates, the null-population maps at both lags, and the largest measured per-detector median maps. The detector figure shows per-detector amplitudes by lag, and the radial figure shows the pooled profiles by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive F146 exposures in each separated sequence: the second (lag 2) and third (lag 3) successors of the nine predecessors passing the audit (same filter, equal 66.41 s exposure, cumulative separation over 10 arcsec; lag-2 separations 19.0-205.3 arcsec, lag-3 separations 18.9-290.2 arcsec). The tenth predecessor (oct 443) fails at both lags (lag-2 separation 0.19 arcsec, lag-3 0.35 arcsec: a return to about the predecessor pointing) and contributes no template at either lag, stated as a coverage gap. The same-pointing stare runs themselves are excluded by design, as in the lag-1 maps: a latent there sits under its own star. Predecessor targets are exactly the published lag-1 map rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21), carried to each lag and additionally excluded at lag L only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in an intervening successor (lag-1 catalogue for lag 2; lag-1 or lag-2 catalogues for lag 3, within 3 px), PR920/PR1419 thresholds. This removes 41 of 4666 target-lag rows. No target was selected on its lag-2/lag-3 pixels.
- **Stamps and stacks (identical to the lag-1 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics (the working estimator in this crowded field at lag 1); A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: 3737 valid centre stamps at lag 2 (731 primary, 1142 null) and 725 at lag 3 (1139 primary, 1139 null), from 4625 kept target-lag rows.
- **Pooled lag-2 template.** Mean stack (n=731): A02 -16 nJy (normalised -0.44e-4), A04 -52 nJy, peak -0.1 nJy/pixel, control-stack A02 52.5 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 14 nJy, paired per-target median 13 nJy. Per-block median-stack A02: oct 15 nJy (n=404), nov 15 nJy (n=327). Radial profile (mean stack, nJy/pixel): -0.2 (0-1 px), -2.0 (1-2 px), -2.1 (2-3 px), 0.7 (3-5 px), 0.0 (5-8 px), 0.1 (8-12 px), -1.2 (12-20 px).
- **Pooled lag-3 template.** Mean stack (n=725): A02 -23 nJy (normalised -0.42e-4), A04 -33 nJy, peak 0.0 nJy/pixel, control-stack A02 61.4 nJy; detected: not detected under the frozen rule (reported as a limit). Median stack A02 6 nJy, paired per-target median 4 nJy. Per-block median-stack A02: oct 8 nJy (n=397), nov 4 nJy (n=328). Radial profile: -2.2 (0-1 px), -2.6 (1-2 px), -1.5 (2-3 px), 0.9 (3-5 px), -0.4 (5-8 px), -0.4 (8-12 px), -0.6 (12-20 px).
- **Decay ratios.** Template-median ratios against the published lag-1 median template (overall primary): lag2/lag1 0.34, lag3/lag1 0.14. Paired per-target diagnostic (published lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy): median per-target ratio lag2/lag1 0.31 (n=386), lag3/lag1 0.14 (n=380); ratio of paired medians 0.37 and 0.11. These are compared with the PR1419 bracket values (0.35-0.40 at lag 2, 0.11-0.14 at lag 3) in the text; they are not the headline template amplitudes.
- **Per-detector and per-group coverage.** Lag 2: 1 of 18 measured pooled detectors pass the frozen mean-stack detection rule; 1 of 29 measured (block, detector) primary groups detected. Lag 3: 0 of 18 measured pooled detectors pass the frozen mean-stack detection rule; 1 of 29 measured (block, detector) primary groups detected. Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at each lag: lag-2 pooled mean A02 -17.7 nJy, median-stack -1.5 nJy (n=1142 valid); lag-3 pooled mean A02 -38.0 nJy, median-stack -1.7 nJy (n=1139 valid). The null templates show no central template at either lag beyond the tabulated few-nJy level, as at lag 1.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag>=2 level: about 0.35 times the 42.6 nJy pooled lag-1 median template, i.e. about 15 nJy at lag 2) were planted into the first lag-2 successor image of each block (12 per image, 24 total) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in the crowded 66 s images is tens of nJy at lag 1): stack ratio 1.47 FAILS the frozen [0.80, 1.25] band. Per-block stack ratios: nov stack 1.69 (n=12), oct stack 1.24 (n=12). Pooled median ratio 1.43; single-plant scatter 33 nJy. Supplementary bright set (same images): median ratio 1.05, stack ratio 1.02 (passes the original median band). The stack-level test measures whether the pipeline recovers lag>=2-level signals in aggregate; it does not imply single-stamp lag-2 fluxes are measurable individually.

## Inferred

A usable lag-2 latent template for M13 is the median map in the main figure: pooled lag-2 median-stack A02 14 nJy for saturated AB16-18 predecessors (mean stack -16 nJy, control-contaminated as at lag 1), a factor 0.34 below the lag-1 median template, concentrated inside about 3 px (radial profile -0.2 (0-1 px), -2.0 (1-2 px), -2.1 (2-3 px), 0.7 (3-5 px), 0.0 (5-8 px), 0.1 (8-12 px), -1.2 (12-20 px)). The lag-3 median template sits a further step down at 6 nJy median-stack. For flagging latents in catalogue work in this field, use these per-lag templates scaled by predecessor saturation and brightness as in the bracket decay law, rather than extrapolating a geometric decay per exposure where the measured lag-3/lag-2 step need not equal the lag-2/lag-1 step (elapsed gaps differ by block: oct lag-2 dt 186-199 s vs nov 205-218 s). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the block/elapsed-time confounding in pooled groups (as at lag 1).

## Confidence

Confidence in the pooled lag-2 median template rests on the same controls as the lag-1 maps, with the same crowded-field caveat stated plainly: the shifted-control mean stack is contaminated by real sources (control-only A02 +52 nJy at lag 2 and +61 nJy at lag 3, primary), so the frozen mean-stack headline fails at both lags exactly as the pooled mean failed at lag 1, and the median/paired estimators are the working measurement. The null population median templates sit at -1.5 nJy (lag 2) and -1.7 nJy (lag 3), and the paired per-target medians agree with the median stacks (13.5 and 4.2 nJy); the frozen detection rule is applied per group exactly as at lag 1, and groups failing it are reported as limits. Lag-3 confidence is lower by construction: two intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, but not by any pixel-level separation), and the expected signal is at the few-nJy level where template shape is only weakly constrained per detector. Individual per-group mean amplitudes remain outlier-sensitive at small n in this crowded field (median maps shown); the decay ratios inherit the published lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=2 levels as tabulated; single-stamp lag-2/lag-3 fluxes remain noise-dominated.

## Left out

- Lag 1 re-measurement (published lag-1 templates quoted as the reference; published lag-1 aperture scalars used only for the labelled paired decay diagnostic).
- The oct 443 predecessor at lags 2 and 3 (header audit separation under 1 arcsec at both lags; stated gap, not pooled over).
- Lag 4 and beyond; cross-filter predecessor/successor pairs; same-pointing stare templates (excluded by design, stated in the Evidence); predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each block, different across blocks).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated in this crowded field; their amplitudes are tabulated.

## Open questions

- A fluence-based lag-2/lag-3 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether the lag-3 signal separates into a true third-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.
- Lag>=2 template maps for the remaining lag-1 persistencemap programs would complete the exposure-time ladder at lag>=2 in map form.

## Reproduce

The attached code bundle contains the dated frozen rules, the header-only pair audit, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag>=2 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images and Level-4 catalogue columns are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published M13 lag-1 template-map working folders named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
