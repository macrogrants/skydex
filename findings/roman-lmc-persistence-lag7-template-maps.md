---
id: roman-lmc-persistence-lag7-template-maps
name: Roman WFI lag-7 persistence latent template map in the LMC field (program 1006)
short_description: Lag-7 latent template map, LMC program 1006 - pooled primary A02 -276 nJy (1018 audited, no lag-7 pair)
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-7 latent template map per detector and filter for saturated AB 16-18 predecessors in Roman program 1006 (LMC field), extending the frozen lag-1 stacking method of the published LMC lag-1 template maps (roman-lmc-persistence-latent-template-maps) to the seventh successor only and leaving lags 2-6 to their own products and lag 1 un-restacked: 4046 kept target-lag rows after catalogue contamination exclusions, 2056 valid primary centre stamps. A separated-pair header audit comes first. Program 1006 passes 632 of 737 lag-7 all-predecessor windows (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs pass at lag 7 (cumulative shifts 158.6-417.2 arcsec; dt from predecessor 12.7-13.7 min). Program 1018 passes 0 of 858 lag-7 windows, stated as found. Its within-epoch repeats are same-pointing (median step shift 0.3 arcsec, latent inseparable from the star, excluded) and its only separated transitions fail the equal-exposure-time or every-step-gap rules at lag 7, so program 1018 is not measured at lag 7 and no 1018 successor stamp is read. The pooled lag-7 primary template (mean stack) has A02 -276 +/- 38 nJy (normalised -3.66e-4, A04 -840 nJy, peak -17.5 nJy/pixel, control-stack A02 518.5 nJy, not detected (reported as a limit) under the frozen rule), against a median-stack diagnostic of -29 nJy, a paired per-target median of -106 nJy, and a null-population (unsaturated AB19-21) pooled mean A02 of -347.8 +/- 64.5 nJy (median -52.1 nJy). Template-median decay against the lag-1 LMC median template (lag-1 pooled median-stack A02 29.1 nJy) is -0.99 at lag7/lag1 (overall, primary); the paired per-target diagnostic gives a median lag7/lag1 ratio of -0.11 for targets with lag-1 paired A02 above 30 nJy (n=762). Frozen planted recovery at lag-7 levels (expected A02 10/20/40 nJy, n=36) gives stack ratio 7.03 (fails the frozen [0.80, 1.25] band; pooled median ratio -4.99), and a supplementary bright set recovers with median ratio 0.34 and stack ratio 1.99.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps-lmc-lag7
batch_count: 4046
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-persistence-lag7-template-maps/fig2_detectors.png
    label: Per-detector lag-7 template amplitudes for program 1006 pooled over filter - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors.
  - src: findings/assets/roman-lmc-persistence-lag7-template-maps/fig3_radial.png
    label: Pooled radial profile of the lag-7 template map for program 1006 - primary signal (blue circles), null-population signal (dotted) and lag-7 primary control stack (grey dashed).
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-persistence-lag7-template-maps/fig1_maps.png
  figure_caption: Lag-7 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors in program 1006. Left to right on the top row - pooled primary mean stack (headline), pooled primary median stack, pooled null-population mean stack. Remaining panels are median maps for the largest measured lag-7 (filter, detector) groups. Common colour scale in nJy per pixel. Program 1018 has no qualifying separated lag-7 pair (audit 0 of 858) and appears in no panel.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1006 lag-7 persistence template
- Roman WFI program 1018 lag-7 audit (no qualifying separated pair)
summary_rows:
- label: Searched
  value: 4046 kept target-lag rows from 10296 program 1006 predecessor targets (16 frozen pairs, 8 filters, 18 detectors); program 1018 passes 0 of 858 lag-7 windows and is not measured
  dim: Saturated AB16-18 primary plus unsaturated AB19-21 null population, exact lag-1 LMC map target rows
- label: Pooled lag-7 primary template (mean stack)
  value: A02 -276 +/- 38 nJy, normalised -3.66e-4, A04 -840 nJy, peak -17.5 nJy/pixel
  dim: n=2056 valid primary centre stamps, control-stack A02 518.5 nJy, limit
- label: Decay against lag 1 (lag-1 LMC median template)
  value: template-median lag7/lag1 -0.99, paired lag7/lag1 -0.11 (lag-1 paired A02 over 30 nJy, n=762)
  dim: Lag-1 pooled median-stack A02 29.1 nJy (muse_lmcpersistencemap); diagnostic only
- label: Null population (unsaturated AB19-21)
  value: lag-7 mean A02 -347.8 +/- 64.5 nJy, median -52.1 nJy
  dim: Null template measured with the identical stamp pipeline at lag 7
- label: Per-detector and per-group coverage
  value: 0 of 18 pooled detectors detected, 0 of 71 measured (filter, detector) primary groups detected
  dim: Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables
- label: Planted recovery at lag-7 levels
  value: frozen stack ratio 7.03 (fails band [0.80, 1.25]), median -4.99; bright median 0.34, stack 1.99
  dim: n=36 frozen plants at expected A02 10/20/40 nJy (first 3 lag-7 successor images) plus 12 bright supplementary; single-stamp scatter 1686 nJy
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1006 (Large Magellanic Cloud field; program 1018 audited, not measured at lag 7); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published lag-1 LMC template-map target list for program 1006 (read-only); lag-7 successors are the seventh exposure after each predecessor in the same separated sequences.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1006 (1018 headers audited)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Lag-7 template A02 -276 nJy pooled (mean stack, program 1006); null population -347.8 nJy; 1018 no lag-7 pair
reproduce:
  command: sh findings/code/roman-lmc-persistence-lag7-template-maps/run_all.sh
  files:
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/run_all.sh
    label: Commands in the order they were run
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/run_gated.sh
    label: Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/RULES.md
    label: Frozen dated rules (2026-12-14) with any mechanics amendments, written before any lag-7 successor pixel stamp was read or target selected for lag 7
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/00_audit_pairs.py
    label: Separated-pair audit from exposure headers only for lag 7 (1006 frozen 16 of 16 pass, 632 of 737 all-predecessor windows; 1018 0 of 858, stated gap)
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/01_select.py
    label: Target selection - exact lag-1 LMC map predecessor rows for program 1006 carried to lag-7 successors with successor and intervening (lags 1-6) catalogue contamination exclusions
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/02_stack.py
    label: Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, lag 7)
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/stamps_lib.py
    label: Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 LMC maps)
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/03_templates.py
    label: Frozen mean-stack template maps at lag 7, aperture amplitudes, bootstrap errors and detection rule
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/03b_median.py
    label: Median-stack and paired-median diagnostic table at lag 7
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/03c_medmaps.py
    label: Median-stack template maps used in the figure
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/03d_decay.py
    label: Decay diagnostic at lag 7 - template-median ratio against the lag-1 LMC maps and paired per-target diagnostic
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/04_planted.py
    label: Planted recovery at lag-7 levels (10/20/40 nJy frozen set, first 3 lag-7 successor images) plus supplementary bright set, dense-field geometry
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/05_fig.py
    label: Figure script (lag-7 template maps, per-detector amplitudes, radial profile)
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/06_entry.py
    label: Generator of this entry
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/calio.py
    label: HTTP range reader for Level-2 cal images
  - path: findings/code/roman-lmc-persistence-lag7-template-maps/catread.py
    label: HTTP range reader for Level-4 catalogue columns
  - path: findings/assets/roman-lmc-persistence-lag7-template-maps/fig1_maps.png
    label: Lag-7 template maps - pooled primary mean stack (headline), pooled primary median stack, pooled null-population mean stack, and median maps for the largest measured lag-7 (filter, detector) groups
  - path: findings/assets/roman-lmc-persistence-lag7-template-maps/fig2_detectors.png
    label: Per-detector lag-7 A02 amplitudes for program 1006 pooled over filter - normalised primary (top) and raw primary versus null population (bottom), with bootstrap errors
  - path: findings/assets/roman-lmc-persistence-lag7-template-maps/fig3_radial.png
    label: Pooled radial profile of the lag-7 template map - primary signal, null-population signal and lag-7 primary control stack
  - path: findings/assets/roman-lmc-persistence-lag7-template-maps/tables.txt
    label: All tables at lag 7 (mean-stack amplitudes, median diagnostic, radial profile, decay diagnostic, pair audit, target counts, planted recovery)
---

## Evidence

The published lag-1 template maps for the LMC fields (roman-lmc-persistence-latent-template-maps, programs 1006 and 1018) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and filter, give a quantified null in these dense fields, and explicitly leave lag>=2 unmeasured. The LMC lag-2/lag-3 template-map task scopes lag>=4 out explicitly, the LMC lag-4 template-map task scopes lag>=5 out explicitly, the LMC lag-5 template-map task scopes lag>=6 out explicitly, the LMC lag-6 template-map task scopes lag>=7 out explicitly, and the deep-field decay law (roman-wfi-persistence-decay-law) measures lags 1-3 only as forced aperture medians in programs 1049/1084 (lag2/lag1 paired median 0.20; lag3/lag1 0.13 by ratio of medians). The parallel deep-field lag-4-to-lag-9 map task covers programs 1049/1062/1084 only. A grep of Skydex findings and of the lag-1, lag-2, lag-4, lag-5 and lag-6 LMC and deep-field lag-4-to-lag-9 folders before this task found no lag-7 template-map product for programs 1006 or 1018, so this entry is the distinct LMC lag-7 map product - lag 7 only, not a re-run of lags 1-6 - with the published lag-1 templates and the deep-field decay values quoted as references, not refitted as the headline.

A separated-pair audit was run first (header inventory only, in the bundle). Program 1006 (744 exposures, 8 filters by 93) passes 632 of 737 lag-7 all-predecessor windows under the frozen rule (same filter, equal exposure time, every step gap under 15 min, cumulative shift over 60 arcsec), and all 16 frozen pairs (the earliest two separated lag-1 pairs per filter of the lag-1 maps) pass at lag 7 with step shifts of 66.8 arcsec, cumulative shift 158.6-417.2 arcsec, and dt from predecessor of 12.7-13.7 min. Program 1018 (865 F146 exposures in three segments at different pointings and rolls) passes 0 of 858 lag-7 windows, stated as found. Within-epoch consecutive shifts have median 0.3 arcsec, so within-epoch repeats are same-pointing and the latent sits under the star at any lag (excluded by design, stated here and in the frozen rules), and the only separated transitions (segment-A last to the 19.0 s tile-jump exposure in 10.71 min; tile jump to segment-B first exposure after 12.0 days) fail the equal-exposure-time or every-step-gap rules at lag 7. Program 1018 is therefore not measured at lag 7 and no 1018 successor stamp is read; it is a stated coverage gap.

The main figure shows the pooled lag-7 primary mean and median templates, the null-population map, and the largest measured per-group median maps. The detector figure shows per-detector amplitudes at lag 7 for program 1006, and the radial figure shows the pooled profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag-7 successor pixel was read or target selected for lag 7; dated rules in the bundle, pair audit from exposure headers only).** Program 1006 only, lag 7 only. Successors are the seventh exposure after each predecessor in the 16 frozen pairs. Predecessor targets are exactly the lag-1 LMC map rows for program 1006 (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21 capped at 30 per (filter, detector)), carried to lag 7 and additionally excluded at lag 7 only by catalogue tests frozen in advance - a successor-catalogue source at the pixel (lag-7 catalogue, within 2.5 px) or a bright source on the pixel in any intervening successor (lag-1, lag-2, lag-3, lag-4, lag-5 or lag-6 catalogues, within 3 px, same flux test). This removes 6250 of 10296 target-lag rows. No target was selected on its lag-7 pixels, and all lag-1 to lag-7 catalogues for the frozen pairs exist (0 missing of 1296 distinct det-exp checks over 72 distinct successor exposures (112 pair-lag slots) in the keys inventory). Program 1018 contributes no lag-7 pair (audit gap above); no cross-filter, unequal-exposure-time or long-gap successor is substituted.
- **Stamps and stacks (identical to the lag-1 LMC maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-7 Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps: 3140 valid centre stamps (2056 primary, 1084 null), from 4046 kept target rows.
- **Pooled lag-7 template (program 1006).** Mean stack (n=2056): A02 -276 nJy (normalised -3.66e-4), A04 -840 nJy, peak -17.5 nJy/pixel, control-stack A02 518.5 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 -29 nJy, paired per-target median -106 nJy. Radial profile (mean stack, nJy/pixel): -27.2 (0-1 px), -31.1 (1-2 px), -23.0 (2-3 px), -9.6 (3-5 px), 1.7 (5-8 px), -6.2 (8-12 px), -2.6 (12-20 px).
- **Decay diagnostic.** Template-median ratio against the lag-1 LMC median template (overall primary; lag-1 median-stack A02 29.1 nJy): lag7/lag1 -0.99. Paired per-target diagnostic (lag-1 LMC aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as in the deep-field decay law): median per-target ratio lag7/lag1 -0.11 (n=762); ratio of paired medians 1.66. This is a diagnostic on a lag-1 reference that is itself a dense-field null-ward median, compared in the text with the deep-field PR920 aperture values 0.20 (lag 2, paired) and 0.13 (lag 3, ratio of medians); it is not the headline template amplitude.
- **Per-detector and per-group coverage (program 1006).** 0 of 18 pooled detectors pass the frozen mean-stack detection rule; 0 of 71 measured (filter, detector) primary groups detected. Per-filter median-stack A02 (primary): F062 -21 nJy, F087 -14 nJy, F106 -25 nJy, F129 -14 nJy, F146 -48 nJy, F158 -32 nJy, F184 -72 nJy. Insufficient groups are listed in the tables with counts, not amplitudes; pooled groups are measured even where per-group counts fall below threshold.
- **Null population.** Unsaturated AB19-21 predecessors measured identically at lag 7: pooled mean A02 -347.8 nJy, median-stack -52.1 nJy (n=1084 valid). The null template is the operational control for any central signal in the primary template.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy (the lag>=2 levels of the lag-2/lag-3 task, kept identical so the stack ratio is comparable across lags; the deep decay expectation at lag 7 is at or below the lag-2 level, of order a few nJy on the LMC lag-1 median template) were planted into the first 3 lag-7 successor detector-images of program 1006 (12 per image, 36 total; dense-field placement geometry frozen in the rules) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter in these dense 66 s images was about 275 nJy in the lag-1 planted test): stack ratio 7.03 FAILS the frozen [0.80, 1.25] band. Per-image stack ratios: r0100601001001001008_0001 wfi01 stack 3.47 (n=12), r0100601001001001008_0001 wfi02 stack 20.91 (n=12), r0100601001001001008_0001 wfi03 stack -4.24 (n=12). Pooled median ratio -4.99; single-plant scatter 1686 nJy. Supplementary bright set (same images): median ratio 0.34, stack ratio 1.99 (fails the original median band). The stack-level test measures whether the pipeline recovers lag-7-level signals in aggregate in dense fields; it does not imply single-stamp lag-7 fluxes are measurable individually.

## Inferred

The lag-7 latent template for the LMC field is the map in the main figure - pooled primary mean/median A02 values -276 / -29 nJy for saturated AB16-18 predecessors in program 1006, with radial profile -27.2 (0-1 px), -31.1 (1-2 px), -23.0 (2-3 px), -9.6 (3-5 px), 1.7 (5-8 px), -6.2 (8-12 px), -2.6 (12-20 px) - and the template-median decay ratio against the lag-1 LMC median template -0.99. Whether the lag-7 template passes the frozen detection rule, and whether the primary template stands above the null template and the control stack at the tabulated levels, is read from those tabulated values. In these dense fields the lag-1 maps already showed a large negative mean-stack suppression affecting primary and null alike, so a lag-7 primary amplitude is a latent measurement only to the extent that the mean, median, paired and null estimators agree as tabulated, and otherwise it is a quantified limit. No decay-law extrapolation to lag 7 in the LMC fields is recommended from these values alone (the deep-field PR920 law stops at lag 3), and program 1018 contributes no lag-7 template (same-pointing within-epoch repeats excluded; separated transitions fail the frozen pair rules). Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the filter/pair confounding in pooled groups (the F146 pairs are 60.09 s, the others 66.41 s).

## Confidence

Confidence is governed by the dense-field systematics stated in advance and measured at lag 1 - single-stamp scatter far larger in program 1006 than in the deep fields, a large lag-1 control stack, and a lag-1 planted test that failed its band at 40-160 nJy. Pooled lag-7 amplitudes are therefore credible only where mean, median, paired and null estimators agree as tabulated, and per-group mean amplitudes at small n are reported as limits. Six intervening exposures can contribute their own latents to the same pixel at lag 7 (guarded by the frozen intervening-catalogue exclusion, but not by pixel-level separation). The decay ratio inherits the lag-1 LMC median-template uncertainty (a +29 nJy median diagnostic on a null-ward mean stack), so a ratio near a zero or negative lag-1 reference is unstable and is reported as a diagnostic only. The planted stack test bounds aggregate bias at lag-7 levels as tabulated.

## Left out

- Lag-1, lag-2, lag-3, lag-4, lag-5 and lag-6 re-measurement (published lag-1 LMC templates quoted as the reference; lag-1 aperture scalars used only for the labelled paired decay diagnostic; lags 2-3 are the separate lag-2/lag-3 product and lag 4 is the separate lag-4 LMC product, lag 5 is the separate lag-5 LMC product and lag 6 is the separate lag-6 LMC product).
- Program 1018 at lag 7 (0 of 858 lag-7 windows pass the frozen separated-pair rule, stated as found; within-epoch repeats are same-pointing and excluded; the tile-jump and 12-day transitions are not substituted at lag 7).
- Lag 8 and beyond; cross-filter predecessor/successor pairs; unequal-exposure-time or long-gap successors; predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant 1.9 min cadence; lag-7 dt 12.7-13.7 min).
- The remaining separated lag-7 windows of program 1006 (632 all-predecessor windows pass the audit; the frozen earliest-two-pairs-per-filter sample is what is stacked here).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template map summarised here is in the tables and figures. Mean-stack per-group maps are not shown individually because in dense fields at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- Stacking the remaining separated lag-7 windows of program 1006 would test whether the frozen earliest-pair template is stable against pair choice in dense fields, and would shrink the pooled bootstrap errors.
- A fluence-based lag-7 template (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at this lag as it may at lag 1.
- Whether any lag-7 signal separates into a true seventh-exposure decay step or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only separated-pair audit for programs 1006/1018 at lag 7, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors at lag 7, the median diagnostic, the decay diagnostic against the lag-1 LMC reference, the planted recovery at lag-7 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published lag-1 LMC template-map working folder named in the scripts. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
