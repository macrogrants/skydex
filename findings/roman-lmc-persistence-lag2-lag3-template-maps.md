---
id: roman-lmc-persistence-lag2-lag3-template-maps
name: 'Roman WFI lag-2 and lag-3 persistence latent template maps in the LMC field (program 1006)'
short_description: 'Lag-2/lag-3 latent template maps, LMC program 1006: lag-2 A02 -315 nJy, lag-3 A02 -215 nJy (pooled mean stacks)'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps per detector and filter for saturated AB 16-18 predecessors in Roman program 1006 (LMC field), extending the frozen lag-1 stacking method of the published LMC lag-1 template maps (roman-lmc-persistence-latent-template-maps) to the second and third successors: 16137 kept target-lag rows (8726 at lag 2, 7411 at lag 3 after catalogue contamination exclusions), 3941 valid primary centre stamps at lag 2 and 3444 at lag 3. A separated-pair header audit comes first: program 1006 passes 712 of 742 lag-2 and 696 of 741 lag-3 all-predecessor windows (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs pass at both lags (cumulative shifts 133.6 arcsec at lag 2 and 200.4 arcsec at lag 3; dt 3.6-4.0 min and 5.4-5.9 min). Program 1018 passes 0 of 863 lag-2 and 0 of 862 lag-3 windows: its within-epoch repeats are same-pointing (median step shift 0.3 arcsec, latent inseparable from the star, excluded) and its only separated transitions fail the equal-exposure-time or step-gap rules, so program 1018 is not measured at lag>=2. The pooled lag-2 primary template (mean stack) has A02 -315 +/- 29 nJy (normalised -4.26e-4, A04 -981 nJy, peak -14.7 nJy/pixel), the lag-3 pooled primary template has A02 -215 +/- 28 nJy (normalised -2.86e-4, A04 -438 nJy). Median-stack diagnostics give pooled A02 -22 nJy at lag 2 and -8 nJy at lag 3, against null-population (unsaturated AB19-21) pooled mean A02 -319.2 +/- 76.5 nJy at lag 2 and -282.0 +/- 51.6 nJy at lag 3. Template-median decay ratios against the lag-1 LMC median template are -0.76 at lag 2 and -0.28 at lag 3 (overall, primary); the paired per-target diagnostic gives median lag/lag-1 ratios of -0.10 (lag 2) and -0.13 (lag 3) for targets with lag-1 paired A02 above 30 nJy. Frozen planted recovery at lag>=2 levels (expected A02 10/20/40 nJy, n=36) gives stack ratio -5.43 (fails the frozen [0.80, 1.25] band; pooled median ratio -7.66), and a supplementary bright set recovers with median ratio 0.95 and stack ratio 0.99.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps-lmc-lag2-lag3
batch_count: 16137
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 (blue) and lag-3 (orange) template amplitudes for program 1006 pooled over filter - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag for program 1006 - primary signal at lag 2 (blue circles) and lag 3 (orange circles), null-population signals (dotted) and the lag-2 primary control stack (grey dashed).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1006. Top row left to right - lag-2 pooled primary mean stack (headline), lag-2 pooled primary median stack, lag-2 null-population mean stack. Bottom row - lag-3 pooled primary mean stack, lag-3 pooled primary median stack, lag-3 null-population mean stack, and the largest measured per-group median maps at lag 2 and lag 3. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1006 lag-2 lag-3 persistence templates
- Roman WFI program 1018 lag>=2 audit (no qualifying separated pair)
summary_rows:
- label: 'Searched'
  value: '16137 kept target-lag rows (8726 lag 2, 7411 lag 3) from 10296 program 1006 predecessor targets; saturated AB16-18 primary plus unsaturated AB19-21 null population'
  dim: 'Program 1006 only at lag>=2 (16 frozen pairs, 8 filters, all 18 detectors, both lags); program 1018 audit 0 of 863 lag-2 and 0 of 862 lag-3 windows, not measured'
- label: 'Pooled lag-2 primary template (mean stack)'
  value: 'A02 -315 +/- 29 nJy, normalised -4.26e-4; A04 -981 nJy; peak -14.7 nJy/pixel'
  dim: 'n=3941 valid primary centre stamps; control-stack A02 534.8 nJy; limit'
- label: 'Pooled lag-3 primary template (mean stack)'
  value: 'A02 -215 +/- 28 nJy, normalised -2.86e-4; A04 -438 nJy; peak -5.9 nJy/pixel'
  dim: 'n=3444 valid primary centre stamps; control-stack A02 483.7 nJy; limit'
- label: 'Decay against lag 1 (lag-1 LMC median template)'
  value: 'template-median lag2/lag1 -0.76, lag3/lag1 -0.28; paired lag2/lag1 -0.10, lag3/lag1 -0.13'
  dim: 'against the lag-1 LMC median template (overall primary median A02 +29 nJy); paired diagnostic restricted to lag-1 paired A02 over 30 nJy'
- label: 'Null population (unsaturated AB19-21)'
  value: 'lag-2 mean A02 -319.2 +/- 76.5 nJy (median -41.9); lag-3 mean A02 -282.0 +/- 51.6 nJy (median -37.4)'
  dim: 'Null templates measured with the identical stamp pipeline at both lags'
- label: 'Per-detector and per-group coverage'
  value: 'lag 2 - 0 of 18 pooled detectors detected, 0 of 108 measured groups detected; lag 3 - 0 of 18 detectors, 0 of 108 groups'
  dim: 'Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables'
- label: 'Planted recovery at lag>=2 levels'
  value: 'frozen stack ratio -5.43 (fails band [0.80, 1.25]), median -7.66; bright median 0.95, stack 0.99'
  dim: 'n=36 frozen plants at expected A02 10/20/40 nJy (first 3 lag-2 successor images) plus 12 bright supplementary; single-stamp scatter 337 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1006 (Large Magellanic Cloud field; program 1018 audited, not measured at lag>=2); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published lag-1 LMC template-map target list for program 1006 (read-only); lag-2/lag-3 successors are the next exposures in the same separated sequences.'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: 'Roman Space Telescope WFI commissioning data, program 1006 (1018 headers audited)'
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-2 template A02 -315 nJy and lag-3 A02 -215 nJy pooled (mean stacks, program 1006); null populations tabulated'
reproduce:
  command: sh findings/code/roman-lmc-persistence-lag2-lag3-template-maps/run_all.sh
  files:
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with mechanics amendments, written before any lag-2 or lag-3 successor pixel stamp was read'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/00_audit_pairs.py
    label: 'Separated-pair audit from exposure headers only (lag-2/lag-3 windows for 1006 and 1018; frozen 16 pairs pass at both lags; 1018 passes none)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/01_select.py
    label: 'Target selection: exact lag-1 LMC map predecessor rows (program 1006) carried to lag 2/3 successors with catalogue contamination exclusions'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 LMC maps)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/03b_median.py
    label: 'Median-stack and paired-median diagnostic table by lag'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/03d_decay.py
    label: 'Lag-2/lag-3 decay ratios: template-median ratios against the lag-1 LMC maps and paired per-target diagnostic'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/04_planted.py
    label: 'Planted recovery at lag>=2 levels (10/20/40 nJy frozen set) plus supplementary bright set, dense-field geometry'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/05_fig.py
    label: 'Figure script (template maps by lag, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published lag-1 LMC template maps)'
  - path: findings/code/roman-lmc-persistence-lag2-lag3-template-maps/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (pattern copied from the published lag-1 LMC template maps)'
  - path: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig1_maps.png
    label: 'Template maps by lag: lag-2 pooled mean (headline), lag-2 median, lag-2 null mean, lag-3 pooled mean, lag-3 median, lag-3 null mean, largest lag-2 and lag-3 per-group median maps'
  - path: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors'
  - path: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the lag-2 and lag-3 template maps'
  - path: findings/assets/roman-lmc-persistence-lag2-lag3-template-maps/tables.txt
    label: 'All tables by lag (mean-stack amplitudes, median diagnostic, radial profiles, decay ratios, pair audit, target counts, planted recovery)'
---

## Evidence

The published lag-1 template maps for the LMC fields (roman-lmc-persistence-latent-template-maps, programs 1006 and 1018) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and filter, give a quantified null in these dense fields (program 1006 pooled primary mean-stack A02 -216 +/- 23 nJy with a +529 nJy control stack, median-stack A02 +29 nJy; no group passing its frozen detection rule), and explicitly leave lag 2 and lag 3 unmeasured. The earlier LMC aperture-bracket measurement (roman-lmc-persistence-latent-measurement) documents a 100-200 nJy predecessor-pixel suppression in these fields. The deep-field decay law (roman-wfi-persistence-decay-law) measures lag-2/lag-3 latent fluxes only as forced aperture medians in programs 1049/1084 (lag2/lag1 paired median 0.20; lag3/lag1 0.13 by ratio of medians), and the deep-field lag-2/lag-3 template maps cover programs 1049/1062/1084 only. No lag-2 or lag-3 template-map product for program 1006 or 1018 exists in Skydex or in the muse_persist / muse_lag2 folders checked before this task, so this entry is the distinct LMC lag>=2 map product: the same frozen stacking method as the lag-1 LMC maps carried to the second and third successors in the same separated sequences, with the published lag-1 templates and the deep-field decay values quoted as references, not refitted as the headline.

A separated-pair audit was run first (header inventory only, in the bundle). Program 1006 (744 exposures, 8 filters by 93) passes 712 of 742 lag-2 and 696 of 741 lag-3 all-predecessor windows under the frozen rule (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs (the earliest two separated lag-1 pairs per filter of the lag-1 maps) pass at both lags with step shifts of 66.8 arcsec, cumulative shifts of 133.6 arcsec (lag 2) and 200.4 arcsec (lag 3), and dt from predecessor of 3.6-4.0 min (lag 2) and 5.4-5.9 min (lag 3). Program 1018 (865 F146 exposures in three segments at different pointings and rolls) passes 0 of 863 lag-2 and 0 of 862 lag-3 windows: within-epoch consecutive shifts have median 0.3 arcsec, so within-epoch repeats are same-pointing and the latent sits under the star at any lag (excluded by design, stated here and in the frozen rules), and the only separated transitions (segment-A last to the 19.0 s tile-jump exposure in 10.71 min; tile jump to segment-B first exposure after 12.0 days) fail the equal-exposure-time or every-step-gap rules at lag>=2. Program 1018 is therefore not measured at lag>=2 and no 1018 successor stamp is read; it is a stated coverage gap, unlike its separate lag-1 tile-jump group in the lag-1 maps.

The main figure shows the pooled lag-2 and lag-3 primary mean and median templates, the null-population maps at both lags, and the largest measured per-group median maps. The detector figure shows per-detector amplitudes by lag for program 1006, and the radial figure shows the pooled profiles by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-2/lag-3 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Program 1006 only. Successors are the second (lag 2) and third (lag 3) exposures after each predecessor in the 16 frozen pairs (earliest two separated lag-1 pairs per filter; audit above). Predecessor targets are exactly the lag-1 LMC map rows for program 1006 (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21 capped at 30 per (filter, detector)), carried to each lag and additionally excluded at lag L only by catalogue tests frozen in advance: a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in an intervening successor (lag-1 catalogue for lag 2; lag-1 or lag-2 catalogues for lag 3; within 3 px, same flux test). This removes 4455 of 20592 target-lag rows. No target was selected on its lag-2/lag-3 pixels. Program 1018 contributes no lag>=2 pair (audit gap above); no cross-filter, unequal-exposure-time or long-gap successor is substituted.
- **Stamps and stacks (identical to the lag-1 LMC maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: 12455 valid centre stamps at lag 2 (3941 primary, 2764 null) and 3444 at lag 3 (3444 primary, 2306 null), from 16137 kept target-lag rows.
- **Pooled lag-2 template (program 1006).** Mean stack (n=3941): A02 -315 nJy (normalised -4.26e-4), A04 -981 nJy, peak -14.7 nJy/pixel, control-stack A02 534.8 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 -22 nJy, paired per-target median -90 nJy. Radial profile (mean stack, nJy/pixel): -34.4 (0-1 px), -35.1 (1-2 px), -24.8 (2-3 px), -10.2 (3-5 px), -7.2 (5-8 px), -6.5 (8-12 px), -5.7 (12-20 px).
- **Pooled lag-3 template (program 1006).** Mean stack (n=3444): A02 -215 nJy (normalised -2.86e-4), A04 -438 nJy, peak -5.9 nJy/pixel, control-stack A02 483.7 nJy; detected: not detected under the frozen rule (reported as a limit). Median stack A02 -8 nJy, paired per-target median -82 nJy. Radial profile: -21.9 (0-1 px), -24.1 (1-2 px), -13.1 (2-3 px), 1.0 (3-5 px), -0.2 (5-8 px), -0.6 (8-12 px), -2.0 (12-20 px).
- **Decay ratios.** Template-median ratios against the lag-1 LMC median template (overall primary; lag-1 median-stack A02 +29 nJy): lag2/lag1 -0.76, lag3/lag1 -0.28. Paired per-target diagnostic (lag-1 LMC aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as in the deep-field decay law): median per-target ratio lag2/lag1 -0.10 (n=1485), lag3/lag1 -0.13 (n=1307); ratio of paired medians 1.68 and 1.22. These are compared with the deep-field PR920 aperture values 0.20 (lag 2, paired) and 0.13 (lag 3, ratio of medians) in the text; they are diagnostics on a lag-1 reference that is itself a dense-field null-ward median, and are not the headline template amplitudes.
- **Per-detector and per-group coverage (program 1006).** Lag 2: 0 of 18 pooled detectors pass the frozen mean-stack detection rule; 0 of 108 measured (filter, detector) primary groups detected. Lag 3: 0 of 18 pooled detectors pass the frozen mean-stack detection rule; 0 of 108 measured (filter, detector) primary groups detected. Per-filter median-stack A02 (primary): lag 2 (F062 -7 nJy, F087 -18 nJy, F106 -23 nJy, F129 -43 nJy, F146 -21 nJy, F158 -47 nJy, F184 -85 nJy); lag 3 (F062 -25 nJy, F087 14 nJy, F106 -9 nJy, F129 -9 nJy, F146 -0 nJy, F158 -16 nJy, F184 -17 nJy). Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at each lag: lag-2 pooled mean A02 -319.2 nJy, median-stack -41.9 nJy (n=2764 valid); lag-3 pooled mean A02 -282.0 nJy, median-stack -37.4 nJy (n=2306 valid). The null templates are the operational control for any central signal in the primary templates at each lag.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag>=2 levels: the deep-field decay expectation, about 0.2 times a lag-1 template, applied to the LMC lag-1 median template of +29 nJy gives of order 6 nJy at lag 2, so 10/20/40 nJy brackets the expected levels) were planted into the first 3 lag-2 successor detector-images of program 1006 (12 per image, 36 total; dense-field placement geometry frozen in the rules) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in these dense 66 s images was about 275 nJy in the lag-1 planted test): stack ratio -5.43 FAILS the frozen [0.80, 1.25] band. Per-image stack ratios: r0100601001001001003_0001 wfi01 stack -8.73 (n=12), r0100601001001001003_0001 wfi02 stack -1.97 (n=12), r0100601001001001003_0001 wfi03 stack -5.57 (n=12). Pooled median ratio -7.66; single-plant scatter 337 nJy. Supplementary bright set (same images): median ratio 0.95, stack ratio 0.99 (passes the original median band). The stack-level test measures whether the pipeline recovers lag>=2-level signals in aggregate in dense fields; it does not imply single-stamp lag-2 fluxes are measurable individually. The lag-1 LMC planted test at 40-160 nJy failed its band (median -0.73, stack -0.26); the same dense-field systematics apply here and are reported as run.

## Inferred

The lag>=2 latent templates for the LMC field are the maps in the main figure: pooled lag-2 and lag-3 mean/median A02 values -315 / -22 nJy and -215 / -8 nJy for saturated AB16-18 predecessors in program 1006, with radial profiles -34.4 (0-1 px), -35.1 (1-2 px), -24.8 (2-3 px), -10.2 (3-5 px), -7.2 (5-8 px), -6.5 (8-12 px), -5.7 (12-20 px) (lag 2) and -21.9 (0-1 px), -24.1 (1-2 px), -13.1 (2-3 px), 1.0 (3-5 px), -0.2 (5-8 px), -0.6 (8-12 px), -2.0 (12-20 px) (lag 3), and template-median decay ratios against the lag-1 LMC median template of -0.76 (lag 2) and -0.28 (lag 3). Whether either lag passes the frozen detection rule, and whether the primary template stands above the null template and the control stack at the tabulated levels, is read from those tabulated values: in these dense fields the lag-1 maps already showed a large negative mean-stack suppression affecting primary and null alike, so a lag>=2 primary amplitude is a latent measurement only to the extent that the mean, median, paired and null estimators agree as tabulated, and otherwise it is a quantified limit. No decay-law extrapolation to lag>=2 in the LMC fields is recommended from these values alone, and program 1018 contributes no lag>=2 template (same-pointing within-epoch repeats excluded; separated transitions fail the frozen pair rules). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the filter/pair confounding in pooled groups (the F146 pairs are 60.09 s, the others 66.41 s).

## Confidence

Confidence is governed by the dense-field systematics stated in advance and measured at lag 1: single-stamp scatter (bootstrap errors, paired percentiles, planted scatter) is far larger in program 1006 than in the deep fields, the lag-1 control stack was +529 nJy at A02, and the lag-1 planted test failed its band at 40-160 nJy. Pooled lag>=2 amplitudes are therefore credible only where mean, median, paired and null estimators agree as tabulated, and per-group mean amplitudes at small n are reported as limits. Two intervening exposures can contribute their own latents to the same pixel at lag 3 (guarded by the frozen intervening-catalogue exclusion, but not by pixel-level separation). The decay ratios inherit the lag-1 LMC median-template uncertainty (a +29 nJy median diagnostic on a null-ward mean stack), so ratios near a zero or negative lag-1 reference are unstable and are reported as diagnostics only. The planted stack test bounds aggregate bias at lag>=2 levels as tabulated.

## Left out

- Lag 1 re-measurement (published lag-1 LMC templates quoted as the reference; lag-1 aperture scalars used only for the labelled paired decay diagnostic).
- Program 1018 at lag>=2 (0 of 863 lag-2 and 0 of 862 lag-3 windows pass the frozen separated-pair rule; within-epoch repeats are same-pointing and excluded, stated here and in the frozen rules; the tile-jump and 12-day transitions are not substituted at lag>=2).
- Lag 4 and beyond; cross-filter predecessor/successor pairs; unequal-exposure-time or long-gap successors; predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant 1.9 min cadence; lag-2 dt 3.6-4.0 min, lag-3 dt 5.4-5.9 min).
- The remaining separated lag-2/lag-3 windows of program 1006 (712 lag-2 and 696 lag-3 all-predecessor windows pass the audit; the frozen earliest-two-pairs-per-filter sample is what is stacked here).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because in dense fields at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- Stacking the remaining separated lag-2/lag-3 windows of program 1006 would test whether the frozen earliest-pair templates are stable against pair choice in dense fields, and would shrink the pooled bootstrap errors.
- A fluence-based lag-2/lag-3 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether any lag-3 signal separates into a true third-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only separated-pair audit for programs 1006/1018, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 LMC reference, the planted recovery at lag>=2 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published lag-1 LMC template-map working folder named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
