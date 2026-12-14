---
id: roman-1007-persistence-lag-5-template-map
name: 'Program 1007 persistence lag-5 latent template maps'
short_description: '1007 lag-5 latent template maps: A primary A02 -69 nJy, null 53 nJy, limits as tabulated'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-5 persistence latent template maps for program 1007, extending the lag-1 maps product (roman-1007-persistence-latent-template-maps), the lag-2/lag-3 maps product (roman-1007-persistence-lag-2-lag-3-template-maps) and the lag-4 maps product (roman-1007-persistence-lag-4-template-map) on the same Sample A/C predecessor sequences: Sample A 16 same-filter visit jumps and Sample C 7 cross-filter filter-block boundaries, reported separately and never pooled with each other. Lag 5 here is the exposure five steps after the predecessor in inventory order, repeat 1 of the following visit (the successor visit has only four repeats, so no repeat 5 exists; cumulative predecessor shifts 342-623 arcsec Sample A and about 1363 arcsec Sample C; lag-5 gaps 7.42-8.12 min Sample A and 7.69-8.32 min Sample C; same successor filter and exposure time as the lag-1 successor for all 23 pairs). Lags 1-4 are not re-stamped and their published amplitudes are quoted for decay context. lag5 Sample A primary saturated AB16-18: mean-stack A02 -69 +/- 41 nJy (n=345 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median 2 nJy, control A02 40 nJy; lag5 Sample A bright saturated AB<16: mean-stack A02 21 +/- 27 nJy (n=797 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 17 nJy, paired median 15 nJy, control A02 45 nJy; lag5 Sample A null unsaturated AB19-21: mean-stack A02 53 +/- 60 nJy (n=910 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 3 nJy, paired median 3 nJy, control A02 35 nJy; lag5 Sample C primary: mean-stack A02 57 +/- 57 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 4 nJy, paired median -1 nJy, control A02 12 nJy; lag5 Sample C bright: mean-stack A02 23 +/- 26 nJy (n=278 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 15 nJy, paired median 16 nJy, control A02 28 nJy; lag5 Sample C null: mean-stack A02 92 +/- 91 nJy (n=339 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 2 nJy, paired median -4 nJy, control A02 54 nJy. Lag-5 Sample-A primary per-detector groups pass the frozen rule in 0 of 15 measured detectors. The frozen latent-level planted test (expected A02 10/20/40 nJy, n=36, levels kept identical to the lag-2/3/4 maps for comparability) gives stack ratio 0.52 and median ratio 0.83 against the frozen stack band 0.80-1.25 (FAIL); a supplementary bright planted set gives median ratio 1.04 and stack ratio 1.00 (PASS-order), as run.'
claim_type: measurement
status: candidate
kind: persistence-lag5-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1007-persistence-lag-5-template-map/fig2_detectors.png
    label: 'Per-detector lag-5 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/roman-1007-persistence-lag-5-template-map/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal at lag 5, Sample-C primary signal, and the lag-5 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-persistence-lag-5-template-map/fig1_maps.png
  figure_caption: 'Lag-5 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: Sample-A pooled primary mean (headline), primary median and bright mean maps. Bottom row: Sample-A null-population mean map, Sample-C primary mean map and Sample-C primary median map. Common colour scale in nJy per pixel, set from the lag-5 Sample-A primary centre.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-5 latent template maps
- 1007 Sample-A separated-pointing lag-5 sequences
- 1007 Sample-C cross-filter boundary lag-5 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-5 successors (repeat 1 of the following visit); 3445 lag-5 target rows, 138 successor detector-images, 2794 valid centre stamps'
  dim: 'Same successor filter and exposure time as lag 1 for all 23 lag-5 pairs, but a new pointing (header audit); Samples A and C never pooled'
- label: 'Lag 5 Sample A same-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 -69 +/- 41 nJy (n=345 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 1 nJy, paired 2 nJy, control 40 nJy; template-median ratio to lag 1 0.01 (bright mean-stack A02 21 +/- 27 nJy (n=797 valid centre stamps; null mean-stack A02 53 +/- 60 nJy (n=910 valid centre stamps)'
- label: 'Lag 5 Sample C cross-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 57 +/- 57 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 4 nJy, paired -1 nJy, control 12 nJy; template-median ratio to lag 1 0.04 (bright mean-stack A02 23 +/- 26 nJy (n=278 valid centre stamps; null mean-stack A02 92 +/- 91 nJy (n=339 valid centre stamps)'
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 5 0 of 15 measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag-5 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio 0.52, median ratio 0.83, frozen stack band 0.80-1.25 gives FAIL; bright set median 1.04, stack 1.00 (PASS-order)'
  dim: 'n=36 frozen and n=12 bright plants in real lag-5 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-5 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-5 latent templates: Sample-A primary A02 -69 nJy (mean stack)'
reproduce:
  command: 'sh findings/code/roman-1007-persistence-lag-5-template-map/run_all.sh'
  files:
  - path: findings/code/roman-1007-persistence-lag-5-template-map/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/run_stack.sh
    label: 'Resume-safe gated launcher for the stamp extraction step (per-image files skipped if present)'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/RULES.md
    label: 'Frozen dated rules (2026-12-14) with pair audit and scope limits, written before any lag-5 successor pixel stamp was read for this task'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/00_audit_pairs.py
    label: 'Header-only lag-5 pair audit from the published program 1007 exposure inventory'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/01_select.py
    label: 'Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-5 contamination exclusions (Sample-C lag-1 to lag-4 intervening flags and lag-5 successor flags for all rows computed from the L4 catalogues by the identical test) and lag-5 crowding covariates'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/02_stack.py
    label: 'Level-2 range-read lag-5 successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/stamps_lib.py
    label: 'Frozen 41 by 41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/03_templates.py
    label: 'Frozen mean-stack lag-5 template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/03d_decay.py
    label: 'Decay ratios against the published lag-1, lag-3 and lag-4 template amplitudes, and paired per-target diagnostic against the lag-1 aperture scalars'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/04_planted.py
    label: 'Planted latent recovery at lag-5 levels (frozen set, stack-ratio verdict) plus supplementary bright set'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/catread.py
    label: 'Remote parquet column reader used for the successor catalogues'
  - path: findings/code/roman-1007-persistence-lag-5-template-map/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1007-persistence-lag-5-template-map/fig1_maps.png
    label: 'Lag-5 template maps: Sample-A pooled primary mean (headline) and median, bright and null-population mean maps, and Sample-C pooled primary mean and median maps, common colour scale'
  - path: findings/assets/roman-1007-persistence-lag-5-template-map/fig2_detectors.png
    label: 'Per-detector Sample-A lag-5 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors'
  - path: findings/assets/roman-1007-persistence-lag-5-template-map/fig3_radial.png
    label: 'Pooled radial profiles for the lag-5 template maps'
  - path: findings/assets/roman-1007-persistence-lag-5-template-map/tables.txt
    label: 'Lag-5 template amplitude tables (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)'
---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap), whose RULES state lags 2-4 excluded; its published overall amplitudes read at generation time are: Sample A primary mean-stack A02 71 +/- 11 nJy (n=354 valid centre stamps, DETECTED under the frozen rule); Sample A bright mean-stack A02 143 +/- 24 nJy (n=793 valid centre stamps, DETECTED under the frozen rule); Sample A nullpop mean-stack A02 -14 +/- 23 nJy (n=926 valid centre stamps, not detected, reported as a limit under the frozen rule); Sample C primary mean-stack A02 54 +/- 34 nJy (n=127 valid centre stamps, not detected, reported as a limit under the frozen rule). The lag-2/lag-3 product `roman-1007-persistence-lag-2-lag-3-template-maps` (muse_lag2maps1007) excludes lag 4 from its frozen scope; its summary on disk at generation time reads: lag2 A bright mean A02 70 +/- 22 nJy (median-stack 58, n=788, detected True); lag2 A nullpop mean A02 -5 +/- 13 nJy (median-stack 2, n=922, detected False); lag2 A primary mean A02 25 +/- 14 nJy (median-stack 26, n=354, detected False); lag2 C bright mean A02 -195 +/- 217 nJy (median-stack 49, n=280, detected False); lag2 C nullpop mean A02 -10 +/- 117 nJy (median-stack -3, n=339, detected False); lag2 C primary mean A02 -32 +/- 57 nJy (median-stack 22, n=126, detected False); lag3 A bright mean A02 27 +/- 20 nJy (median-stack 33, n=792, detected False); lag3 A nullpop mean A02 -4 +/- 16 nJy (median-stack 1, n=921, detected False); lag3 A primary mean A02 10 +/- 11 nJy (median-stack 16, n=356, detected False); lag3 C bright mean A02 -271 +/- 214 nJy (median-stack 29, n=278, detected False); lag3 C nullpop mean A02 -6 +/- 58 nJy (median-stack 3, n=338, detected False); lag3 C primary mean A02 -30 +/- 48 nJy (median-stack 24, n=125, detected False). The lag-4 product `roman-1007-persistence-lag-4-template-map` (muse_lag4maps1007) covers lag 4 only, its summary on disk at generation time reads: A bright mean A02 4 +/- 22 nJy (median-stack 27, n=792, detected False); A nullpop mean A02 -6 +/- 16 nJy (median-stack 1, n=915, detected False); A primary mean A02 9 +/- 10 nJy (median-stack 10, n=356, detected False); C bright mean A02 -119 +/- 171 nJy (median-stack 22, n=280, detected False); C nullpop mean A02 -26 +/- 33 nJy (median-stack -4, n=336, detected False); C primary mean A02 -28 +/- 30 nJy (median-stack 22, n=123, detected False). The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag>=4 map product (muse_lag4mapsdeep, lags 4-9 for 1049/1062/1084) and the Kepler lag-4 product (1087 only) cover disjoint programs. This entry is the 1007 lag-5 map product; lags 1-4 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-5 stamp).** Program 1007 visits have exactly four repeats (136 visits, repeats 1-4; no repeat 5 exists), so the lag-5 successor is defined here as the exposure five steps after the predecessor in inventory order: repeat 1 of the visit following the lag-1 successor visit. For all 23 pairs (16 Sample A, 7 Sample C) it has the same filter and exposure time as the lag-1 successor, but a new pointing: separation from the lag-1 pointing is 114 arcsec or 499 arcsec (Sample A, by sequence type) and 228 arcsec (Sample C); cumulative separation from the predecessor is 342-623 arcsec (Sample A) and about 1363 arcsec (Sample C). Header gaps from predecessor are 7.417-8.124 min (Sample A) and 7.687-8.316 min (Sample C). This geometry change at the lag-5 boundary (lags 1-4 share the successor-visit pointing; lag 5 does not) is stated wherever lag-5 amplitudes are compared with lags 1-4.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-5 contamination exclusions (intervening lags 1-4 within 3 px, or the lag-5 successor within 2.5 px above threshold) leave 3445 lag-5 target rows over 138 successor detector-images (2794 valid centre stamps). Sample-C intervening flags for lags 1-4 and the lag-5 successor flags for all rows were computed from the L4 catalogues by the identical nearest-source test in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1/2/3/4 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates at lag 5 (mean stack headline).** lag5 Sample A primary saturated AB16-18: mean-stack A02 -69 +/- 41 nJy (n=345 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median 2 nJy, control A02 40 nJy; lag5 Sample A bright saturated AB<16: mean-stack A02 21 +/- 27 nJy (n=797 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 17 nJy, paired median 15 nJy, control A02 45 nJy; lag5 Sample A null unsaturated AB19-21: mean-stack A02 53 +/- 60 nJy (n=910 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 3 nJy, paired median 3 nJy, control A02 35 nJy; lag5 Sample C primary: mean-stack A02 57 +/- 57 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 4 nJy, paired median -1 nJy, control A02 12 nJy; lag5 Sample C bright: mean-stack A02 23 +/- 26 nJy (n=278 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 15 nJy, paired median 16 nJy, control A02 28 nJy; lag5 Sample C null: mean-stack A02 92 +/- 91 nJy (n=339 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 2 nJy, paired median -4 nJy, control A02 54 nJy
- **Decay against lags 1, 3 and 4 (diagnostic).** Template-median ratios (lag-5 median-stack A02 over the published lag-1, lag-3 and lag-4 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio to lag 1 is 0.01 (to lag 3 0.06, to lag 4 0.09); Sample-C primary 0.04 (to lag 3 0.16, to lag 4 0.18). Radial profile of the lag-5 Sample-A primary mean signal (nJy per pixel) is -6.8 (0-1 px), -7.8 (1-2 px), -9.4 (2-3 px), -5.7 (3-5 px), -7.8 (5-8 px), -10.9 (8-12 px), -3.2 (12-20 px). Elapsed time, lag count and (from lag 5) successor pointing are confounded; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in 0 of 15 measured at lag 5. Across all defined groups at lag 5, 1 of 198 measured groups pass the frozen rule (the single passer is a per-detector bright group, tabulated with the multiple-groups caveat and not claimed as a pooled template). Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Primary: symclean mean -50 +/- 40 nJy (median-stack 1, paired 4, n=336); not_symclean mean -633 +/- nan nJy (median-stack -38, paired -198, n=9); dens16_le_med mean -105 +/- 54 nJy (median-stack -3, paired 0, n=243); dens16_gt_med mean 17 +/- 19 nJy (median-stack 10, paired 9, n=102); predneigh0 mean -69 +/- 41 nJy (median-stack 1, paired 2, n=345); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_3_5 mean 78 +/- nan nJy (median-stack 45, paired 19, n=7); succdist_gt5 mean -73 +/- 43 nJy (median-stack -0, paired 1, n=338). Bright: symclean mean 36 +/- 21 nJy (median-stack 16, paired 15, n=764); not_symclean mean -374 +/- 441 nJy (median-stack 44, paired 25, n=33); dens16_le_med mean -19 +/- 17 nJy (median-stack 11, paired 12, n=557); dens16_gt_med mean 112 +/- 84 nJy (median-stack 32, paired 28, n=240); predneigh0 mean 21 +/- 27 nJy (median-stack 17, paired 15, n=797); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 435 +/- nan nJy (median-stack 236, paired 220, n=14); succdist_3_5 mean 315 +/- 161 nJy (median-stack 135, paired 79, n=16); succdist_gt5 mean 7 +/- 30 nJy (median-stack 13, paired 13, n=767).
- **Planted recovery at lag-5 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, 36) plus a bright supplementary set (12) were planted into three real lag-5 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack 0.52, median ratio 0.83, FAIL. Bright set: median 1.04, stack 1.00, PASS-order. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 5 (five separated exposures after the predecessor, in the following visit) is the tabulated per-(batch, sample) template, and at lag 5 it is a limit, not a pooled detection: no pooled overall group passes the frozen rule, the Sample-A primary mean stack is negative (median stack about 1 nJy), and the median and paired diagnostics for the saturated groups are small positives, so any central latent five exposures after a saturated predecessor in this field is at or below the tabulated mean-stack amplitudes (bright median-stack diagnostic 17 nJy Sample A, 15 nJy Sample C). For subtracting or flagging latents five separated exposures after a saturated predecessor in this field, these lag-5 limits are the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag>=6, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, and confounding among detector block, sequence, filter, successor pointing (at lag 5) and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1-4 re-measurement (published templates quoted for decay ratios) and lag>=6 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag>=6 separated-successor maps do not exist for this field; lag 6 would be repeat 2 of the lag-5 (following) visit.
- A fluence-normalised lag-5 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit including the lag-5 geometry definition, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the lag-5 template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
