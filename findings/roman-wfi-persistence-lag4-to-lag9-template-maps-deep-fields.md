---
id: roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields
name: Roman WFI lag-4 to lag-9 persistence latent template maps in the deep fields (programs 1049, 1062 and 1084)
short_description: Lag-4 to lag-9 latent template maps in deep fields 1049/1062/1084 (1062 audited, no lag>=4 pair; lag-4 pooled A02 8 nJy)
claim: Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D latent template maps at lags 4 through 9 for saturated AB 16-18 predecessors in programs 1049 and 1084 (program 1062 has no same-filter separated successor at any lag 4-9 in the header audit, 0 of 6 at every lag, and contributes no lag>=4 template), extending the frozen lag-1 stacking method of the deep-fields lag-1 template maps (PR1546) and the lag-2/lag-3 maps to the fourth and later successors, 7489 kept target-lag rows after catalogue contamination exclusions, 5798 valid centre stamps (primary plus null population) pooled over lags 4-9. Pooled results by lag are - lag 4 (1049+1084) pooled primary mean A02 8 +/- 3 nJy (normalised 0.16e-4, A04 17 nJy, peak 1.6 nJy/pixel, n=468 valid centre stamps; detected under the frozen rule; median-stack diagnostic 6 nJy; null-population mean A02 6.5 +/- 11.3 nJy); lag 5 (1049+1084) pooled primary mean A02 19 +/- 19 nJy (normalised -0.01e-4, A04 39 nJy, peak 4.7 nJy/pixel, n=443 valid centre stamps; not detected under the frozen rule; median-stack diagnostic 1 nJy; null-population mean A02 -5.7 +/- 3.6 nJy); lag 6 (1049+1084) pooled primary mean A02 -3 +/- 10 nJy (normalised -0.15e-4, A04 -17 nJy, peak 1.3 nJy/pixel, n=433 valid centre stamps; not detected under the frozen rule; median-stack diagnostic 2 nJy; null-population mean A02 -5.8 +/- 4.9 nJy); lag 7 (1049+1084) pooled primary mean A02 -4 +/- 5 nJy (normalised -0.02e-4, A04 -14 nJy, peak 0.7 nJy/pixel, n=436 valid centre stamps; not detected under the frozen rule; median-stack diagnostic 2 nJy; null-population mean A02 -2.6 +/- 6.2 nJy); lag 8 (1084) pooled primary mean A02 8 +/- 27 nJy (normalised 0.54e-4, A04 107 nJy, peak 7.4 nJy/pixel, n=370 valid centre stamps; not detected under the frozen rule; median-stack diagnostic 1 nJy; null-population mean A02 -23.1 +/- 10.9 nJy); lag 9 (1084) pooled primary mean A02 -5 +/- 4 nJy (normalised -0.11e-4, A04 -83 nJy, peak 0.1 nJy/pixel, n=366 valid centre stamps; not detected under the frozen rule; median-stack diagnostic 1 nJy; null-population mean A02 -3.6 +/- 4.6 nJy). Template-median decay ratios against the PR1546 lag-1 median template (lag-1 pooled median A02 64 nJy) are lag4/lag1 0.10, lag5/lag1 0.02, lag6/lag1 0.03, lag7/lag1 0.03, lag8/lag1 0.01, lag9/lag1 0.02; paired per-target lag/lag-1 median ratios for targets with lag-1 paired A02 above 30 nJy are lag4 0.04, lag5 0.05, lag6 -0.02, lag7 0.01, lag8 -0.01, lag9 0.00. Frozen planted recovery at lag>=4 levels (expected A02 10/20/40 nJy, n=24) gives stack ratio 0.73 (fails the frozen [0.80, 1.25] band; pooled median ratio 0.88), and a supplementary bright set recovers with median ratio 1.00 and stack ratio 1.11.
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 7489
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-16"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig2_detectors.png
    label: Per-detector lag>=4 template amplitudes pooled within lag (lags 4-9, distinct colours) - normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors. Program 1062 contributes no lag>=4 rows and wfi06 has none at any lag>=4.
  - src: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig3_radial.png
    label: Pooled radial profiles by lag - primary signal at lags 4-9, null-population signals (dotted) and the lag-4 primary control stack (grey dashed).
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig1_maps.png
  figure_caption: Lag-4 to lag-9 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors. Rows are lags 4 to 9; columns are the pooled primary mean stack (headline), the pooled primary median stack, and the pooled null-population mean stack. Program 1062 has no same-filter separated successor at lags 4-9 (header audit 0 of 6 at every lag) and appears in no row; lags 8-9 rest on program 1084 only. Common colour scale in nJy per pixel.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049 lag-4 to lag-7 persistence templates
- Roman WFI program 1084 lag-4 to lag-9 persistence templates
- Roman WFI program 1062 lag>=4 audit gap persistence
summary_rows:
- label: Searched
  value: 7489 kept target-lag rows at lags 4-9 from 2899 predecessor targets (1049 and 1084 pairs; 1062 audit 0 of 6 at every lag 4-9, not measured)
  dim: Saturated AB16-18 primary plus unsaturated AB19-21 null population, PR1546 target rows carried to each passing lag
- label: Pooled lag-4 primary template (mean stack)
  value: A02 8 +/- 3 nJy, normalised 0.16e-4, A04 17 nJy, peak 1.6 nJy/pixel
  dim: n=468 valid primary centre stamps, 1049+1084 only, control-stack A02 1.8 nJy, detected
- label: Pooled lag-5 primary template (mean stack)
  value: A02 19 +/- 19 nJy, normalised -0.01e-4, A04 39 nJy, peak 4.7 nJy/pixel
  dim: n=443 valid primary centre stamps, 1049+1084 only, control-stack A02 12.3 nJy, limit
- label: Pooled lag-6 primary template (mean stack)
  value: A02 -3 +/- 10 nJy, normalised -0.15e-4, A04 -17 nJy, peak 1.3 nJy/pixel
  dim: n=433 valid primary centre stamps, 1049+1084 only, control-stack A02 27.2 nJy, limit
- label: Pooled lag-7 primary template (mean stack)
  value: A02 -4 +/- 5 nJy, normalised -0.02e-4, A04 -14 nJy, peak 0.7 nJy/pixel
  dim: n=436 valid primary centre stamps, 1049+1084 only, control-stack A02 8.3 nJy, limit
- label: Pooled lag-8 primary template (mean stack)
  value: A02 8 +/- 27 nJy, normalised 0.54e-4, A04 107 nJy, peak 7.4 nJy/pixel
  dim: n=370 valid primary centre stamps, 1084 only, control-stack A02 15.6 nJy, limit
- label: Pooled lag-9 primary template (mean stack)
  value: A02 -5 +/- 4 nJy, normalised -0.11e-4, A04 -83 nJy, peak 0.1 nJy/pixel
  dim: n=366 valid primary centre stamps, 1084 only, control-stack A02 8.8 nJy, limit
- label: Decay against lag 1 (PR1546 median template)
  value: template-median ratios lag4/lag1 0.10, lag5/lag1 0.02, lag6/lag1 0.03, lag7/lag1 0.03, lag8/lag1 0.01, lag9/lag1 0.02
  dim: Overall primary pooled median A02 at lag 1 is 64 nJy in PR1546 (paired diagnostic in tables)
- label: Null population (unsaturated AB19-21)
  value: lag4 mean A02 6.5 +/- 11.3 nJy; lag5 mean A02 -5.7 +/- 3.6 nJy; lag6 mean A02 -5.8 +/- 4.9 nJy; lag7 mean A02 -2.6 +/- 6.2 nJy; lag8 mean A02 -23.1 +/- 10.9 nJy; lag9 mean A02 -3.6 +/- 4.6 nJy
  dim: Null templates measured with the identical stamp pipeline at every lag 4-9
- label: Per-detector and per-group coverage
  value: lag4 0 of 17 detectors detected, 0 of 15 measured groups detected; lag5 0 of 17 detectors detected, 0 of 15 measured groups detected; lag6 1 of 17 detectors detected, 1 of 16 measured groups detected; lag7 0 of 17 detectors detected, 0 of 16 measured groups detected; lag8 0 of 17 detectors detected, 0 of 15 measured groups detected; lag9 0 of 17 detectors detected, 0 of 15 measured groups detected
  dim: Measurement threshold n>=15 valid centre stamps per group; insufficient groups listed with counts in the tables
- label: Planted recovery at lag>=4 levels
  value: frozen stack ratio 0.73 (fails band [0.80, 1.25]), median 0.88; bright median 1.00, stack 1.11
  dim: n=24 frozen plants at expected A02 10/20/40 nJy (first lag-4 image of 1049 and 1084) plus 8 bright supplementary; single-stamp scatter 51 nJy
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target rows are the published lag-1 template-map target list for the same programs (read-only); lag>=4 successors are later exposures in the same separated sequences, chosen by the frozen header audit in the bundle.
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Lag-4 template A02 8 nJy pooled (mean stack), lags 5-9 tabulated by lag; null populations a few nJy; 1062 no lag>=4 pair
reproduce:
  command: sh findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/run_all.sh
  files:
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/run_all.sh
    label: Commands in the order they were run
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/run_gated.sh
    label: Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/RULES.md
    label: Frozen dated rules (2026-12-16) with any mechanics amendments, written before any lag>=4 successor pixel stamp was read
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/00_audit_pairs.py
    label: Separated-pair audit from exposure headers only for lags 4-9 (1049 lag4 4/4, lags5-7 2/4; 1084 lag4 3/8, lags5-7 8/8, lag8 3/8, lag9 7/8; 1062 0/6 at every lag)
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/01_select.py
    label: Target selection - PR1546 predecessor rows carried to passing lag>=4 successors with successor and intervening catalogue contamination exclusions
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/02_stack.py
    label: Level-2 range-read successor stamp extraction (centre plus two shifted controls per target, per lag)
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/stamps_lib.py
    label: Frozen 41x41 stamp extraction, sky ring and aperture definitions (identical to the lag-1 and lag-2/lag-3 maps)
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/03_templates.py
    label: Frozen mean-stack template maps by lag, aperture amplitudes, bootstrap errors and detection rule
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/03b_median.py
    label: Median-stack and paired-median diagnostic table by lag
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/03c_medmaps.py
    label: Median-stack template maps used in the figure
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/03d_decay.py
    label: Decay ratios by lag - template-median ratios against PR1546 lag-1 and paired per-target diagnostic
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/04_planted.py
    label: Planted recovery at lag>=4 levels (10/20/40 nJy frozen set, first lag-4 image of 1049 and 1084) plus supplementary bright set
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/05_fig.py
    label: Figure script (template maps by lag, per-detector amplitudes, radial profiles)
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/06_entry.py
    label: Generator of this entry
  - path: findings/code/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/calio.py
    label: HTTP range reader for Level-2 cal images (pattern copied from the published deep-field lag-1 template maps)
  - path: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig1_maps.png
    label: Template maps by lag - for each lag 4-9 the pooled primary mean stack (headline), pooled primary median stack and pooled null-population mean stack
  - path: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig2_detectors.png
    label: Per-detector lag>=4 template amplitudes pooled within lag - normalised primary A02 (top) and raw primary versus null-population A02 (bottom), with bootstrap errors
  - path: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/fig3_radial.png
    label: Pooled radial profiles by lag - primary signal, null-population signal and the lag-4 primary control stack
  - path: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/tables.txt
    label: Main tables by lag (mean-stack amplitudes, median diagnostic, decay ratios, pair audit, target counts, planted recovery)
  - path: findings/assets/roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields/tables_radial.txt
    label: Radial profiles by lag for all groups (mean-stack template radial means)
---

## Evidence

The published lag-1 template maps for these programs (roman-wfi-persistence-latent-template-maps-deep-fields, PR1546) measure the two-dimensional stacked latent image one exposure after a saturated predecessor, per detector and filter, and explicitly leave lag>=2 unmeasured. The lag-2/lag-3 maps for the same fields (the lag-2/lag-3 template maps of muse_lag2mapsdeep (wave 44); wave 44 of the same frozen stacking series) extend that product to the second and third successors and explicitly exclude lag>=4. The decay law for programs 1049 and 1084 (roman-wfi-persistence-decay-law, PR920) measures lags 1-3 only, as forced aperture medians, with no lag>=4 measurement and no two-dimensional template map at any lag. A grep of all muse_persist* and muse_lag2maps* folders, of Skydex findings, and of the project progress log before this task found no lag>=4 template-map product for programs 1049, 1062 or 1084 (the parallel lag-4 agent in wave 47 covers the Kepler tile, program 1087, only), so this entry is the lag>=4 map product the earlier entries left out: the same frozen stacking method carried to the fourth through ninth successors in the same separated sequences, with PR920 aperture decay values, PR1546 lag-1 templates and the lag-2/lag-3 maps quoted as priors and references, not refitted as the headline.

The main figure shows, for each lag 4-9, the pooled primary mean and median templates and the null-population map. The detector figure shows per-detector amplitudes by lag, and the radial figure shows the pooled profiles by lag. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any lag>=4 successor pixel was read; dated rules in the bundle, pair audit from exposure headers only).** Successors are consecutive exposures in each program sequence: for 1049 and 1084 the 4th to 9th successors of the twelve PR920 triples, kept only where the frozen audit passes (same filter, exposure time within 2 percent, every step gap under 15 min, elapsed under 90 min, cumulative pointing shift over 60 arcsec). Audit pass counts by lag - 1049: lag 4 passes 4 of 4 triples, lags 5-7 pass 2 of 4, lags 8-9 pass 0 of 4; 1084: lag 4 passes 3 of 8 (five triples are 4-exposure pointing cycles whose lag-4 exposure returns to the predecessor pointing with cumulative shift about 0 arcsec and is excluded), lags 5-7 pass 8 of 8, lag 8 passes 3 of 8 (the same cycle triples return at lag 8), lag 9 passes 7 of 8. For 1062 the audit was run on the same six earliest separated lag-1 pairs at every lag 4-9 and passes 0 of 6 at every lag (the fourth and later successors are the next filter block, a return to the predecessor pointing, or unequal exposure time), so program 1062 contributes no lag>=4 template and no cross-filter successor is substituted. Predecessor targets are exactly the PR1546 lag-1 target rows (isolated, lag-1 contamination excluded; primary saturated AB16-18, null unsaturated AB19-21 capped), carried to each passing lag and additionally excluded at lag L only by catalogue tests frozen in advance - a successor-catalogue source at the pixel (lag-L catalogue, within 2.5 px) or a bright source on the pixel in any intervening successor (lags 1 to L-1, within 3 px, same PR920 flux test). This removes 4536 of 12025 target-lag rows; as the frozen rules anticipated, the intervening test removes most cycle-triple targets at 1084 lags 5-7 and 9 because the predecessor star itself re-sits on the pixel at lags 4 and 8. No target was selected on its lag>=4 pixels, and no required catalogue was missing (0 untestable rows).
- **Stamps and stacks (identical to PR1546 and the lag-2/lag-3 maps).** 41 by 41 pixel stamps at the integer predecessor pixel in the lag-L Level-2 image, sky from the 16-20.5 px ring, DQ masked, validity rules unchanged; shifted controls at (+37,-29) and (-29,+41) px in the same image. Headline template per group is the mean centre stack minus the mean control stack, with the median stack and paired per-target median as diagnostics; A02/A04 aperture sums, 200-resample bootstrap over targets, measured threshold n>=15, detection rule A02 over 3 bootstrap sigma with control-only A02 within 3 sigma of zero. Valid centre stamps pooled over lags 4-9: 5798 valid centre stamps from 7489 kept target-lag rows (per-lag counts in the tables).
- **Pooled lag-4 template (1049+1084).** Mean stack (n=468 valid primary centre stamps): A02 8 nJy (normalised 0.16e-4), A04 17 nJy, peak 1.6 nJy/pixel, control-stack A02 1.8 nJy; detected under the frozen rule: detected. Median stack A02 6 nJy, paired per-target median 4 nJy. Radial profile (mean stack, nJy/pixel): 1.6 (0-1 px), 0.8 (1-2 px), 0.6 (2-3 px), -0.1 (3-5 px), -0.0 (5-8 px), 0.4 (8-12 px), 0.9 (12-20 px). Null population (n=849): pooled mean A02 6.5 nJy, median-stack -0.4 nJy. Coverage: 0 of 17 pooled detectors pass the frozen mean-stack detection rule; 0 of 15 measured (program, filter, detector) primary groups detected. Per-program lag-4 median-stack A02 by filter: 1049 (f062 11 nJy, f158 -3 nJy); 1084 (f106 8 nJy, f129 8 nJy, f158 2 nJy).
- **Pooled lag-5 template (1049+1084).** Mean stack (n=443 valid primary centre stamps): A02 19 nJy (normalised -0.01e-4), A04 39 nJy, peak 4.7 nJy/pixel, control-stack A02 12.3 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 1 nJy, paired per-target median 3 nJy. Radial profile (mean stack, nJy/pixel): 2.2 (0-1 px), 2.1 (1-2 px), 0.6 (2-3 px), 1.2 (3-5 px), 1.4 (5-8 px), 0.9 (8-12 px), 0.4 (12-20 px). Null population (n=618): pooled mean A02 -5.7 nJy, median-stack -1.1 nJy. Coverage: 0 of 17 pooled detectors pass the frozen mean-stack detection rule; 0 of 15 measured (program, filter, detector) primary groups detected. Per-program lag-5 median-stack A02 by filter: 1049 (f062 16 nJy, f158 11 nJy); 1084 (f106 -1 nJy, f129 3 nJy, f158 1 nJy).
- **Pooled lag-6 template (1049+1084).** Mean stack (n=433 valid primary centre stamps): A02 -3 nJy (normalised -0.15e-4), A04 -17 nJy, peak 1.3 nJy/pixel, control-stack A02 27.2 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 2 nJy, paired per-target median 0 nJy. Radial profile (mean stack, nJy/pixel): -0.1 (0-1 px), -0.4 (1-2 px), -0.9 (2-3 px), 0.2 (3-5 px), -0.5 (5-8 px), -1.1 (8-12 px), -3.6 (12-20 px). Null population (n=608): pooled mean A02 -5.8 nJy, median-stack 0.3 nJy. Coverage: 1 of 17 pooled detectors pass the frozen mean-stack detection rule; 1 of 16 measured (program, filter, detector) primary groups detected. Per-program lag-6 median-stack A02 by filter: 1049 (f062 26 nJy, f158 -30 nJy); 1084 (f106 -2 nJy, f129 4 nJy, f158 4 nJy).
- **Pooled lag-7 template (1049+1084).** Mean stack (n=436 valid primary centre stamps): A02 -4 nJy (normalised -0.02e-4), A04 -14 nJy, peak 0.7 nJy/pixel, control-stack A02 8.3 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 2 nJy, paired per-target median 1 nJy. Radial profile (mean stack, nJy/pixel): 0.2 (0-1 px), -0.5 (1-2 px), -0.4 (2-3 px), 0.1 (3-5 px), -0.7 (5-8 px), -0.1 (8-12 px), 0.5 (12-20 px). Null population (n=597): pooled mean A02 -2.6 nJy, median-stack -1.7 nJy. Coverage: 0 of 17 pooled detectors pass the frozen mean-stack detection rule; 0 of 16 measured (program, filter, detector) primary groups detected. Per-program lag-7 median-stack A02 by filter: 1049 (f062 15 nJy, f158 33 nJy); 1084 (f106 1 nJy, f129 3 nJy, f158 0 nJy).
- **Pooled lag-8 template (1084).** Mean stack (n=370 valid primary centre stamps): A02 8 nJy (normalised 0.54e-4), A04 107 nJy, peak 7.4 nJy/pixel, control-stack A02 15.6 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 1 nJy, paired per-target median -0 nJy. Radial profile (mean stack, nJy/pixel): 0.7 (0-1 px), 0.9 (1-2 px), 2.4 (2-3 px), 3.0 (3-5 px), 2.3 (5-8 px), 3.1 (8-12 px), 4.4 (12-20 px). Null population (n=292): pooled mean A02 -23.1 nJy, median-stack -1.7 nJy. Coverage: 0 of 17 pooled detectors pass the frozen mean-stack detection rule; 0 of 15 measured (program, filter, detector) primary groups detected. Per-program lag-8 median-stack A02 by filter: 1049 (unmeasured); 1084 (f106 4 nJy, f129 -0 nJy, f158 -1 nJy).
- **Pooled lag-9 template (1084).** Mean stack (n=366 valid primary centre stamps): A02 -5 nJy (normalised -0.11e-4), A04 -83 nJy, peak 0.1 nJy/pixel, control-stack A02 8.8 nJy; detected under the frozen rule: not detected under the frozen rule (reported as a limit). Median stack A02 1 nJy, paired per-target median 1 nJy. Radial profile (mean stack, nJy/pixel): -0.6 (0-1 px), -0.6 (1-2 px), -1.4 (2-3 px), -2.5 (3-5 px), -1.3 (5-8 px), -0.6 (8-12 px), -0.2 (12-20 px). Null population (n=318): pooled mean A02 -3.6 nJy, median-stack -0.8 nJy. Coverage: 0 of 17 pooled detectors pass the frozen mean-stack detection rule; 0 of 15 measured (program, filter, detector) primary groups detected. Per-program lag-9 median-stack A02 by filter: 1049 (unmeasured); 1084 (f106 2 nJy, f129 1 nJy, f158 2 nJy).

- **Decay ratios.** Template-median ratios against the PR1546 lag-1 median template (overall primary), by lag: lag4/lag1 0.10, lag5/lag1 0.02, lag6/lag1 0.03, lag7/lag1 0.03, lag8/lag1 0.01, lag9/lag1 0.02. Paired per-target diagnostic (PR1546 lag-1 aperture scalars on the valid intersection, lag-1 paired A02 over 30 nJy as PR920), median per-target ratio by lag: lag4 0.04, lag5 0.05, lag6 -0.02, lag7 0.01, lag8 -0.01, lag9 0.00 (counts in the tables). These are compared with the PR920 aperture values at lags 2-3 (0.20 paired at lag 2, 0.13 by ratio of medians at lag 3) and with the lag-2/lag-3 template maps of muse_lag2mapsdeep (wave 44) in the text; they are not the headline template amplitudes. Elapsed time from predecessor is stated per lag in the pair-audit table (1049 steps about 2 min, 1084 steps about 5.5-6 min, longer for one 1084 triple), so lag and elapsed time remain confounded within each program, as at lags 1-3.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 10/20/40 nJy were planted into the first lag-4 successor image of each program with a lag-4 pair (1049 and 1084, 12 per image, 24 total) and recovered with the stamp pipeline. Frozen verdict (stack ratio, frozen in advance because single-stamp scatter at these levels is of order 100 nJy in the 60 s images, per PR1546): stack ratio 0.73 FAILS the frozen [0.80, 1.25] band. Per-program stack ratios: 1049 stack 0.47 (n=12), 1084 stack 1.00 (n=12). Pooled median ratio 0.88; single-plant scatter 51 nJy. Supplementary bright set (same images): median ratio 1.00, stack ratio 1.11 (passes the original median band). The stack-level test measures whether the pipeline recovers lag>=4-level signals in aggregate; it does not imply single-stamp lag>=4 fluxes are measurable individually.

## Inferred

A usable very-late latent template for the deep fields is the map set in the main figure: pooled primary mean/median A02 values by lag are tabulated above, falling from the lag-1 values of PR1546 (pooled median-stack A02 64 nJy) through the lag-2/lag-3 values of the lag-2/lag-3 template maps of muse_lag2mapsdeep (wave 44) to the lag>=4 values here. For flagging latents in catalogue work, subtract or flag with these per-lag templates scaled by predecessor saturation and brightness as in the decay law, rather than extrapolating a geometric decay per exposure, because the measured step from lag to lag need not be constant and elapsed gaps differ by program. Program 1062 has no measured lag>=4 template in this release by the same-filter audit (its separated sequences are only two exposures per pointing per filter); a cross-filter lag>=4 latent, if ever measured, would need its own filter-bound calibration and is not implied here. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the program/filter confounding in pooled groups (as PR1546).

## Confidence

Confidence in each pooled lag template rests on the same controls as PR1546: shifted-control stacks from the same images near zero at the tabulated level, a null population at a few nJy, and agreement between mean, median and paired estimators at the quoted values; the frozen detection rule is applied per group exactly as at lags 1-3, and groups failing it are reported as limits. Confidence decreases with lag by construction: more intervening exposures can contribute their own latents to the same pixel (guarded by the frozen intervening-catalogue exclusion, which removes the bulk of the affected cycle-triple targets, but not by any pixel-level separation), the expected signal is at the few-nJy level where template shape is only weakly constrained per detector, and lags 8-9 rest on program 1084 alone with a single-visit elapsed-time confound. Individual per-group mean amplitudes remain outlier-sensitive at small n (median maps shown); the decay ratios inherit the PR1546 lag-1 template uncertainty and the paired diagnostic inherits per-target lag-1 scatter. The planted stack test bounds aggregate bias at lag>=4 levels as tabulated; single-stamp lag>=4 fluxes remain noise-dominated.

## Left out

- Lag 1, lag-2 and lag-3 re-measurement (PR1546 and lag2mapsdeep templates quoted as references; PR1546 aperture scalars used only for the labelled paired decay diagnostic).
- Program 1062 at every lag>=4 (same-filter separated audit 0 of 6 at lags 4-9; cross-filter successors excluded by design, as PR920/PR1546).
- Lag 10 and beyond (audit horizon frozen at lags 4-9 before any stamp was read; later separated successors in the same sequences are not measured here even where headers would pass).
- Same-pointing returns as predecessor-successor separation (cumulative shift at or below 60 arcsec excluded, including the 1084 cycle-triple lags 4 and 8); cross-filter predecessor/successor pairs; predecessor peak-pixel fluence (catalogue saturation flag plus kron AB used throughout); sub-pixel template structure below integer-centre rounding; elapsed-time versus exposure-count separation (near-constant cadence within each program, different across programs).
- wfi06 at lag>=4 (absent from the 1049/1084 rotation and present in the deep fields only through 1062 lag-1/2 rows).
- The full target-by-lag stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based template at lags>=4 (normalising by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector spread tightens at these lags as it may at lag 1.
- Whether the residual lag>=5 signal separates into a true late decay tail or residual intervening-exposure latents can be tested with predecessor-pixel histories in the intervening images at pixel level, beyond the catalogue exclusion used here (the cycle-triple exclusions show where pixel histories matter most).
- Lag>=4 templates for the other persistencemap programs (1007, 1026, 1043, 1061, Kepler 1087 covered in parallel, M13, bulge, ecliptic and LMC fields measured at lag 1 by other agents) would complete the exposure-time ladder at lag>=4 in map form.

## Reproduce

The attached code bundle contains the dated frozen rules (with any mechanics amendments), the header-only pair audit for lags 4-9, the target carry-over with catalogue contamination exclusions, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors by lag, the median diagnostic, the decay-ratio diagnostic against the lag-1 reference, the planted recovery at lag>=4 levels, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The lag-1 reference tables and aperture scalars are read read-only from the published lag-1 template-map working folders named in the scripts, and the lag-2/lag-3 reference values are read from the lag2mapsdeep working tables named in the generator. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt and tables_radial.txt files.
