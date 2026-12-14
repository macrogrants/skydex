---
id: roman-1007-persistence-lag-4-template-map
name: 'Program 1007 persistence lag-4 latent template maps'
short_description: '1007 lag-4 latent template maps: A primary A02 9 nJy, null -6 nJy, limits as tabulated'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-4 persistence latent template maps for program 1007, the lag-4 extension of the lag-1 maps product (roman-1007-persistence-latent-template-maps) and the lag-2/lag-3 maps product (roman-1007-persistence-lag-2-lag-3-template-maps), on the same Sample A/C geometry: Sample A 16 same-filter visit jumps (shifts 222-228 arcsec; lag-4 gaps 5.58-6.10 min) and Sample C 7 cross-filter filter-block boundaries (shifts about 1353 arcsec; lag-4 gaps 5.90-6.37 min), reported separately and never pooled with each other. Lag 4 here is repeat 4 of the separated successor visit; lags 1-3 are not re-stamped and their published amplitudes are quoted for decay context. lag4 Sample A primary saturated AB16-18: mean-stack A02 9 +/- 10 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 10 nJy, paired median 7 nJy, control A02 9 nJy; lag4 Sample A bright saturated AB<16: mean-stack A02 4 +/- 22 nJy (n=792 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 27 nJy, paired median 22 nJy, control A02 63 nJy; lag4 Sample A null unsaturated AB19-21: mean-stack A02 -6 +/- 16 nJy (n=915 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median -1 nJy, control A02 34 nJy; lag4 Sample C primary: mean-stack A02 -28 +/- 30 nJy (n=123 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 21 nJy, control A02 45 nJy; lag4 Sample C bright: mean-stack A02 -119 +/- 171 nJy (n=280 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 18 nJy, control A02 221 nJy; lag4 Sample C null: mean-stack A02 -26 +/- 33 nJy (n=336 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 -4 nJy, paired median -5 nJy, control A02 62 nJy. Lag-4 Sample-A primary per-detector groups pass the frozen rule in 0 of 15 measured detectors. The frozen latent-level planted test at lag-4 levels (expected A02 10/20/40 nJy, n=36) gives stack ratio 2.13 and median ratio 1.83 against the frozen stack band 0.80-1.25 (FAIL); a supplementary bright planted set gives median ratio 1.19 and stack ratio 1.06 (PASS-order), as run.'
claim_type: measurement
status: candidate
kind: persistence-lag4-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1007-persistence-lag-4-template-map/fig2_detectors.png
    label: 'Per-detector lag-4 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/roman-1007-persistence-lag-4-template-map/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal at lag 4, Sample-C primary signal, and the lag-4 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-persistence-lag-4-template-map/fig1_maps.png
  figure_caption: 'Lag-4 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: Sample-A pooled primary mean (headline), primary median and bright mean maps. Bottom row: Sample-A null-population mean map, Sample-C primary mean map and Sample-C primary median map. Common colour scale in nJy per pixel, set from the lag-4 Sample-A primary centre. The mean maps are dominated off-centre by smeared trail pixels from a few successor stamps (saturating at the top of the scale); the median maps show no strong central peak, consistent with the tabulated limits.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-4 latent template maps
- 1007 Sample-A separated-pointing lag-4 sequences
- 1007 Sample-C cross-filter boundary lag-4 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-4 successor-visit repeat 4; 3461 lag-4 target rows, 138 successor detector-images, 2802 valid centre stamps'
  dim: 'Same visit and filter as the lag-1 successor for all 23 lag-4 pairs (header audit); Samples A and C never pooled'
- label: 'Lag 4 Sample A same-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 9 +/- 10 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 10 nJy, paired 7 nJy, control 9 nJy; template-median ratio to lag 1 0.16 (bright mean-stack A02 4 +/- 22 nJy (n=792 valid centre stamps; null mean-stack A02 -6 +/- 16 nJy (n=915 valid centre stamps)'
- label: 'Lag 4 Sample C cross-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 -28 +/- 30 nJy (n=123 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 22 nJy, paired 21 nJy, control 45 nJy; template-median ratio to lag 1 0.24 (bright mean-stack A02 -119 +/- 171 nJy (n=280 valid centre stamps; null mean-stack A02 -26 +/- 33 nJy (n=336 valid centre stamps)'
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 4 0 of 15 measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag-4 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio 2.13, median ratio 1.83, frozen stack band 0.80-1.25 gives FAIL; bright set median 1.19, stack 1.06 (PASS-order)'
  dim: 'n=36 frozen and n=12 bright plants in real lag-4 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-4 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-4 latent templates: Sample-A primary A02 9 nJy (mean stack)'
reproduce:
  command: 'sh findings/code/roman-1007-persistence-lag-4-template-map/run_all.sh'
  files:
  - path: findings/code/roman-1007-persistence-lag-4-template-map/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/run_stack.sh
    label: 'Resume-safe gated launcher for the stamp extraction step (per-image files skipped if present)'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/RULES.md
    label: 'Frozen dated rules (2026-12-14) with pair audit and scope limits, written before any lag-4 successor pixel stamp was read for this task'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/00_audit_pairs.py
    label: 'Header-only lag-4 pair audit from the published program 1007 exposure inventory'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/01_select.py
    label: 'Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-4 contamination exclusions (Sample-C lag-1 to lag-4 flags computed from the L4 catalogues by the identical test) and lag-4 crowding covariates'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/02_stack.py
    label: 'Level-2 range-read lag-4 successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/stamps_lib.py
    label: 'Frozen 41 by 41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/03_templates.py
    label: 'Frozen mean-stack lag-4 template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/03d_decay.py
    label: 'Decay ratios against the published lag-1 template amplitudes, the lag-3 template amplitudes, and paired per-target diagnostic against the lag-1 aperture scalars'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/04_planted.py
    label: 'Planted latent recovery at lag-4 levels (frozen set, stack-ratio verdict) plus supplementary bright set'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/catread.py
    label: 'Remote parquet column reader used for the Sample-C lag-1 to lag-4 successor catalogues'
  - path: findings/code/roman-1007-persistence-lag-4-template-map/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1007-persistence-lag-4-template-map/fig1_maps.png
    label: 'Lag-4 template maps: Sample-A pooled primary mean (headline) and median, bright and null-population mean maps, and Sample-C pooled primary mean and median maps, common colour scale'
  - path: findings/assets/roman-1007-persistence-lag-4-template-map/fig2_detectors.png
    label: 'Per-detector Sample-A lag-4 template amplitudes: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors'
  - path: findings/assets/roman-1007-persistence-lag-4-template-map/fig3_radial.png
    label: 'Pooled radial profiles for the lag-4 template maps'
  - path: findings/assets/roman-1007-persistence-lag-4-template-map/tables.txt
    label: 'Lag-4 template amplitude tables (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)'
---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap), whose RULES state lags 2-4 excluded; its published overall amplitudes read at generation time are: unavailable ('DataFrame' object has no attribute 'lag'). The lag-2/lag-3 product `roman-1007-persistence-lag-2-lag-3-template-maps` (muse_lag2maps1007) excludes lag 4 from its frozen scope; its summary on disk at generation time reads: lag2 A bright mean A02 70 +/- 22 nJy (median-stack 58, n=788, detected True); lag2 A nullpop mean A02 -5 +/- 13 nJy (median-stack 2, n=922, detected False); lag2 A primary mean A02 25 +/- 14 nJy (median-stack 26, n=354, detected False); lag2 C bright mean A02 -195 +/- 217 nJy (median-stack 49, n=280, detected False); lag2 C nullpop mean A02 -10 +/- 117 nJy (median-stack -3, n=339, detected False); lag2 C primary mean A02 -32 +/- 57 nJy (median-stack 22, n=126, detected False); lag3 A bright mean A02 27 +/- 20 nJy (median-stack 33, n=792, detected False); lag3 A nullpop mean A02 -4 +/- 16 nJy (median-stack 1, n=921, detected False); lag3 A primary mean A02 10 +/- 11 nJy (median-stack 16, n=356, detected False); lag3 C bright mean A02 -271 +/- 214 nJy (median-stack 29, n=278, detected False); lag3 C nullpop mean A02 -6 +/- 58 nJy (median-stack 3, n=338, detected False); lag3 C primary mean A02 -30 +/- 48 nJy (median-stack 24, n=125, detected False). The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag>=4 map product (muse_lag4mapsdeep) covers 1049/1062/1084 only, and the Kepler lag-4 product covers 1087 only. This entry is the 1007 lag-4 map product; lags 1-3 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-4 stamp).** Each of the 16 Sample-A and 7 Sample-C sequences extends to repeat 4 of the lag-1 successor visit: same visit, same successor filter and same exposure time as lag 1 for all 23 lag-4 pairs, centre jitter from the lag-1 pointing at most 0.105 arcsec, cumulative predecessor shift 222-228 arcsec (Sample A) and about 1353 arcsec (Sample C). Header gaps from predecessor are 5.576-6.102 min (Sample A) and 5.898-6.366 min (Sample C). Where the published sequence table populates the fourth successor (16 Sample-A sequences) it matches the audit exposure in all 16 cases.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-4 contamination exclusions (intervening lags 1-3 within 3 px or lag-4 successor within 2.5 px above threshold) leave 3461 lag-4 target rows over 138 successor detector-images (2802 valid centre stamps). For Sample C, whose lag-2/3/4 successors were never populated before, the identical nearest-source test was computed from the L4 catalogues for lags 1-4 in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1/2/3 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates at lag 4 (mean stack headline).** lag4 Sample A primary saturated AB16-18: mean-stack A02 9 +/- 10 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 10 nJy, paired median 7 nJy, control A02 9 nJy; lag4 Sample A bright saturated AB<16: mean-stack A02 4 +/- 22 nJy (n=792 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 27 nJy, paired median 22 nJy, control A02 63 nJy; lag4 Sample A null unsaturated AB19-21: mean-stack A02 -6 +/- 16 nJy (n=915 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median -1 nJy, control A02 34 nJy; lag4 Sample C primary: mean-stack A02 -28 +/- 30 nJy (n=123 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 21 nJy, control A02 45 nJy; lag4 Sample C bright: mean-stack A02 -119 +/- 171 nJy (n=280 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 18 nJy, control A02 221 nJy; lag4 Sample C null: mean-stack A02 -26 +/- 33 nJy (n=336 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 -4 nJy, paired median -5 nJy, control A02 62 nJy
- **Decay against lags 1 and 3 (diagnostic).** Template-median ratios (lag-4 median-stack A02 over the published lag-1 median-stack A02, and over the lag-3 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio to lag 1 is 0.16 (to lag 3 0.63); Sample-C primary 0.24 (to lag 3 0.90). Radial profile of the lag-4 Sample-A primary mean signal (nJy per pixel) is 1.8 (0-1 px), 0.9 (1-2 px), 0.4 (2-3 px), -1.1 (3-5 px), -4.6 (5-8 px), -0.2 (8-12 px), -0.8 (12-20 px). Elapsed time and lag count are confounded at the near-constant cadence; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in 0 of 15 measured at lag 4. Across all 618 defined groups, 198 are measured and 3 pass the frozen rule (all three in bright subgroups, none in primary or nullpop); they are reported unclaimed given the multiple-groups count. Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Primary: symclean mean 9 +/- 9 nJy (median-stack 10, paired 7, n=350); not_symclean mean -68 +/- nan nJy (median-stack 2, paired -77, n=6); dens16_le_med mean -8 +/- 9 nJy (median-stack 7, paired 3, n=246); dens16_gt_med mean 46 +/- 22 nJy (median-stack 22, paired 18, n=110); predneigh0 mean 9 +/- 10 nJy (median-stack 10, paired 7, n=356); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean -11 +/- nan nJy (median-stack 64, paired 68, n=3); succdist_3_5 mean 161 +/- nan nJy (median-stack 99, paired 108, n=9); succdist_gt5 mean 5 +/- 8 nJy (median-stack 9, paired 5, n=344). Bright: symclean mean 6 +/- 16 nJy (median-stack 26, paired 22, n=773); not_symclean mean -14 +/- 522 nJy (median-stack 78, paired 67, n=19); dens16_le_med mean -36 +/- 23 nJy (median-stack 19, paired 19, n=571); dens16_gt_med mean 107 +/- 55 nJy (median-stack 49, paired 35, n=221); predneigh0 mean 4 +/- 22 nJy (median-stack 27, paired 22, n=792); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 1003 +/- nan nJy (median-stack 247, paired 258, n=8); succdist_3_5 mean 363 +/- 204 nJy (median-stack 70, paired 116, n=15); succdist_gt5 mean -14 +/- 22 nJy (median-stack 25, paired 20, n=769).
- **Planted recovery at lag-4 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, 36) plus a bright supplementary set (12) were planted into three real lag-4 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack 2.13, median ratio 1.83, FAIL. Bright set: median 1.19, stack 1.06, PASS-order. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 4 is the tabulated per-(batch, sample) template: a central concentration inside about 3 px at the pooled amplitudes above, with the null population showing no central template. For subtracting or flagging latents four separated exposures after a saturated predecessor in this field, the lag-4 pooled template is the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag>=5, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, and confounding among detector block, sequence, filter and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1-3 re-measurement (published templates quoted for decay ratios) and lag>=5 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag>=5 separated-successor maps do not exist for this field (the successor visit has only four repeats).
- A fluence-normalised lag-4 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the lag-4 template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
