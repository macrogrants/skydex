---
id: roman-1007-persistence-lag-2-lag-3-template-maps
name: 'Program 1007 persistence lag-2 and lag-3 latent template maps'
short_description: '1007 lag-2/lag-3 latent template maps: lag2 A primary A02 25 nJy, lag3 10 nJy, nulls near zero'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 persistence latent template maps for program 1007, the lag>=2 extension of the lag-1 maps product (roman-1007-persistence-latent-template-maps), on the same Sample A/C geometry: Sample A 16 same-filter visit jumps (shifts 222-228 arcsec; lag-2 gaps 3.05-3.37 min, lag-3 gaps 4.31-4.73 min) and Sample C 7 cross-filter filter-block boundaries (shifts about 1353 arcsec; lag-2 gaps 3.37-3.63 min, lag-3 gaps 4.64-5.00 min), reported separately and never pooled with each other or across lags. Lag 1 is not re-stamped; published lag-1 amplitudes are quoted for decay ratios. lag2 Sample A primary saturated AB16-18: mean-stack A02 25 +/- 14 nJy (n=354 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 26 nJy, paired median 22 nJy, control A02 19 nJy; lag2 Sample A bright saturated AB<16: mean-stack A02 70 +/- 22 nJy (n=788 valid centre stamps, DETECTED under the frozen rule), median-stack A02 58 nJy, paired median 55 nJy, control A02 55 nJy; lag2 Sample A null unsaturated AB19-21: mean-stack A02 -5 +/- 13 nJy (n=922 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 2 nJy, paired median -4 nJy, control A02 36 nJy; lag2 Sample C primary: mean-stack A02 -32 +/- 57 nJy (n=126 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 26 nJy, control A02 78 nJy; lag2 Sample C bright: mean-stack A02 -195 +/- 217 nJy (n=280 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 49 nJy, paired median 46 nJy, control A02 336 nJy; lag2 Sample C null: mean-stack A02 -10 +/- 117 nJy (n=339 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 -3 nJy, paired median -2 nJy, control A02 131 nJy; lag3 Sample A primary saturated AB16-18: mean-stack A02 10 +/- 11 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 16 nJy, paired median 13 nJy, control A02 15 nJy; lag3 Sample A bright saturated AB<16: mean-stack A02 27 +/- 20 nJy (n=792 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 33 nJy, paired median 28 nJy, control A02 57 nJy; lag3 Sample A null unsaturated AB19-21: mean-stack A02 -4 +/- 16 nJy (n=921 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median -1 nJy, control A02 40 nJy; lag3 Sample C primary: mean-stack A02 -30 +/- 48 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 24 nJy, paired median 30 nJy, control A02 56 nJy; lag3 Sample C bright: mean-stack A02 -271 +/- 214 nJy (n=278 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 29 nJy, paired median 28 nJy, control A02 357 nJy; lag3 Sample C null: mean-stack A02 -6 +/- 58 nJy (n=338 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 3 nJy, paired median 4 nJy, control A02 89 nJy. Lag-2 Sample-A primary per-detector groups pass the frozen rule in 3 of 15 measured detectors (lag-3 1 of 15). The frozen latent-level planted test at lag>=2 levels (expected A02 10/20/40 nJy, n=36) gives stack ratio 1.03 and median ratio 1.13 against the frozen stack band 0.80-1.25 (PASS); a supplementary bright planted set gives median ratio 1.05 and stack ratio 1.08 (PASS-order), as run.'
claim_type: measurement
status: candidate
kind: persistence-lag2-lag3-template-maps
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 template amplitudes for Sample A (normalised primary top; raw primary, bright and null-population A02 bottom), with bootstrap errors.'
  - src: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag: Sample-A primary, bright and null signal at lags 2 and 3, Sample-C primary signal, and the lag-2 Sample-A control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 latent template maps for program 1007 (centre stack minus shifted-control stack). Top row: lag-2 Sample-A pooled primary mean (headline), primary median, bright mean and null-population mean maps. Bottom row: lag-3 Sample-A primary mean and median maps, lag-2 Sample-C primary mean map and lag-3 Sample-C primary mean map. Common colour scale in nJy per pixel, set from the lag-2 Sample-A primary centre.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-2 lag-3 latent template maps
- 1007 Sample-A separated-pointing lag-2 lag-3 sequences
- 1007 Sample-C cross-filter boundary lag-2 lag-3 sequences
summary_rows:
- label: 'Pair audit and searched sample'
  value: 'Samples A (16 sequences) and C (7) extended to lag-2 and lag-3 successor-visit repeats; 6932 lag-target rows, 276 successor detector-images'
  dim: 'Same visit and filter as the lag-1 successor for all 46 lag pairs (header audit); lags never pooled, Samples A and C never pooled'
- label: 'Lag 2 Sample A same-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 25 +/- 14 nJy (n=354 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 26 nJy, paired 22 nJy, control 19 nJy; template-median ratio to lag 1 0.41 (bright mean-stack A02 70 +/- 22 nJy (n=788 valid centre stamps; null mean-stack A02 -5 +/- 13 nJy (n=922 valid centre stamps)'
- label: 'Lag 2 Sample C cross-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 -32 +/- 57 nJy (n=126 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 22 nJy, paired 26 nJy, control 78 nJy; template-median ratio to lag 1 0.25 (bright mean-stack A02 -195 +/- 217 nJy (n=280 valid centre stamps; null mean-stack A02 -10 +/- 117 nJy (n=339 valid centre stamps)'
- label: 'Lag 3 Sample A same-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 10 +/- 11 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 16 nJy, paired 13 nJy, control 15 nJy; template-median ratio to lag 1 0.25 (bright mean-stack A02 27 +/- 20 nJy (n=792 valid centre stamps; null mean-stack A02 -4 +/- 16 nJy (n=921 valid centre stamps)'
- label: 'Lag 3 Sample C cross-filter primary template (saturated AB16-18)'
  value: 'mean-stack A02 -30 +/- 48 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule)'
  dim: 'Median-stack A02 24 nJy, paired 30 nJy, control 56 nJy; template-median ratio to lag 1 0.27 (bright mean-stack A02 -271 +/- 214 nJy (n=278 valid centre stamps; null mean-stack A02 -6 +/- 58 nJy (n=338 valid centre stamps)'
- label: 'Per-detector coverage (Sample A primary)'
  value: 'Lag 2 3 of 15 and lag 3 1 of 15 measured detectors pass the frozen rule'
  dim: 'Detector, sequence and filter partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery at lag>=2 levels'
  value: 'Frozen set (10/20/40 nJy expected) stack ratio 1.03, median ratio 1.13, frozen stack band 0.80-1.25 gives PASS; bright set median 1.05, stack 1.08 (PASS-order)'
  dim: 'n=36 frozen and n=12 bright plants in real lag-2 successor images; single-stamp scatter exceeds the frozen levels, so the stack ratio is the frozen level verdict'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor pool reuses the published lag-1 template-maps target pool (read-only); lag-2/lag-3 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-2/lag-3 latent templates: lag-2 Sample-A primary A02 25 nJy, lag-3 10 nJy (mean stacks)'
reproduce:
  command: 'sh findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with pair audit and scope limits, written before any lag-2 or lag-3 successor pixel stamp was read for this task'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/00_audit_pairs.py
    label: 'Header-only lag-2/lag-3 pair audit from the published program 1007 exposure inventory'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/01_select.py
    label: 'Target selection reusing the lag-1 maps predecessor pool with frozen catalogue-only lag-L contamination exclusions (Sample-C lag-2/3 flags computed from the L4 catalogues by the identical test) and per-lag crowding covariates'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/02_stack.py
    label: 'Level-2 range-read lag-2/lag-3 successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/stamps_lib.py
    label: 'Frozen 41 by 41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps per lag, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/03d_decay.py
    label: 'Decay ratios against the published lag-1 template amplitudes and paired per-target diagnostic against the lag-1 aperture scalars'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/04_planted.py
    label: 'Planted latent recovery at lag>=2 levels (frozen set, stack-ratio verdict) plus supplementary bright set'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/catread.py
    label: 'Remote parquet column reader used for the Sample-C lag-2/3 successor catalogues'
  - path: findings/code/roman-1007-persistence-lag-2-lag-3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig1_maps.png
    label: 'Template maps by lag: lag-2 and lag-3 Sample-A pooled primary mean and median, bright and null mean maps, and Sample-C pooled primary mean maps, common colour scale'
  - path: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig2_detectors.png
    label: 'Per-detector Sample-A template amplitudes by lag: normalised primary (top) and raw primary, bright and null A02 (bottom), with bootstrap errors'
  - path: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles by lag for the template maps'
  - path: findings/assets/roman-1007-persistence-lag-2-lag-3-template-maps/tables.txt
    label: 'All template amplitude tables by lag (overall, per-detector, crowding splits, decay ratios, radial profiles for the pooled groups, planted recovery and the pair audit)'
---

## Evidence

The lag-1 product for this field is `roman-1007-persistence-latent-template-maps` (muse_1007persistencemap): Sample-A primary (saturated AB16-18) mean-stack lag-1 template A02 71.5 +/- 11.5 nJy, bright (saturated AB<16) 142.6 +/- 24.0 nJy, null population (unsaturated AB19-21) -14.1 +/- 22.9 nJy, and Sample-C primary 53.6 +/- 33.8 nJy not detected under its frozen rule. Its RULES state lags 2-4 excluded. The bracket measurement PR1425 (`roman-1007-persistence-latent-measurement`) reports Sample-A saturated AB<15 centre medians of 192, 74, 38, 27 nJy at lags 1-4 (aperture scalars, not maps) and no Sample-C lag>=2 measurement. The deep-field lag-2/lag-3 map product (muse_lag2mapsdeep) covers 1049/1062/1084 only. This entry is the 1007 lag>=2 map product; lag-1 amplitudes are quoted, not re-stamped.

## Measured

- **Pair audit (headers only, frozen before any lag-2/3 stamp).** Each of the 16 Sample-A and 7 Sample-C sequences extends to repeats 2 and 3 of the lag-1 successor visit: same visit, same successor filter and same exposure time as lag 1 for all 46 lag pairs, centre jitter from the lag-1 pointing below 0.1 arcsec, cumulative predecessor shift 222-228 arcsec (Sample A) and about 1353 arcsec (Sample C). Header gaps from predecessor are 3.05-3.37 min (lag 2) and 4.31-4.73 min (lag 3) for Sample A, and 3.37-3.63 / 4.64-5.00 min for Sample C.
- **Sample (frozen).** The predecessor pool is exactly the lag-1 maps pool (3,474 targets: Sample A primary 443, bright 949, nullpop 1,145; Sample C primary 161, bright 359, nullpop 417). Catalogue-only lag-L contamination exclusions (lag 2: intervening lag-1 within 3 px or lag-2 successor within 2.5 px above threshold; lag 3: lags 1-2 within 3 px or lag-3 within 2.5 px) remove 7 rows at lag 2 and 9 at lag 3, leaving 6932 lag-target rows over 276 successor detector-images. For Sample C, whose lag-2/3 successors were never populated before, the identical nearest-source test was computed from the lag-L L4 catalogues in 01_select.py (counts in the audit table). No target was selected on its successor pixels.
- **Stamps and stacks.** Identical to the lag-1 maps: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky, DQ masking, shifted controls at (+37,-29) and (-29,+41) px in the same image, same validity rules, mean centre-minus-control stack as the frozen headline estimator, median stack and per-target paired median as diagnostics, bootstrap errors (200 resamples, fixed seed). Measured requires at least 15 valid centre stamps; detected requires mean A02 positive and above 3 sigma, control-only A02 within 3 sigma of zero, median-stack and paired-median A02 positive, plus (Sample-A pooled overall primary/bright) a positive symmetric-clean mean A02.
- **Pooled templates by lag (mean stack headline).** lag2 Sample A primary saturated AB16-18: mean-stack A02 25 +/- 14 nJy (n=354 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 26 nJy, paired median 22 nJy, control A02 19 nJy; lag2 Sample A bright saturated AB<16: mean-stack A02 70 +/- 22 nJy (n=788 valid centre stamps, DETECTED under the frozen rule), median-stack A02 58 nJy, paired median 55 nJy, control A02 55 nJy; lag2 Sample A null unsaturated AB19-21: mean-stack A02 -5 +/- 13 nJy (n=922 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 2 nJy, paired median -4 nJy, control A02 36 nJy; lag2 Sample C primary: mean-stack A02 -32 +/- 57 nJy (n=126 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 22 nJy, paired median 26 nJy, control A02 78 nJy; lag2 Sample C bright: mean-stack A02 -195 +/- 217 nJy (n=280 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 49 nJy, paired median 46 nJy, control A02 336 nJy; lag2 Sample C null: mean-stack A02 -10 +/- 117 nJy (n=339 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 -3 nJy, paired median -2 nJy, control A02 131 nJy; lag3 Sample A primary saturated AB16-18: mean-stack A02 10 +/- 11 nJy (n=356 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 16 nJy, paired median 13 nJy, control A02 15 nJy; lag3 Sample A bright saturated AB<16: mean-stack A02 27 +/- 20 nJy (n=792 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 33 nJy, paired median 28 nJy, control A02 57 nJy; lag3 Sample A null unsaturated AB19-21: mean-stack A02 -4 +/- 16 nJy (n=921 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 1 nJy, paired median -1 nJy, control A02 40 nJy; lag3 Sample C primary: mean-stack A02 -30 +/- 48 nJy (n=125 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 24 nJy, paired median 30 nJy, control A02 56 nJy; lag3 Sample C bright: mean-stack A02 -271 +/- 214 nJy (n=278 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 29 nJy, paired median 28 nJy, control A02 357 nJy; lag3 Sample C null: mean-stack A02 -6 +/- 58 nJy (n=338 valid centre stamps, not detected, reported as a limit under the frozen rule), median-stack A02 3 nJy, paired median 4 nJy, control A02 89 nJy The mean maps in fig1 show smeared trail pixels from a few successor stamps (the bright and Sample-C mean panels saturate the common colour scale), while the median maps show the small central template; the tabulated mean amplitudes therefore carry their bootstrap errors and median and paired diagnostics alongside.
- **Decay against lag 1 (diagnostic).** Template-median ratios (lag-L median-stack A02 over the published lag-1 median-stack A02) and paired per-target ratios against the lag-1 aperture scalars (restricted to lag-1 paired A02 above 30 nJy) are tabulated in decay_table (in tables.txt): Sample-A primary template-median ratio 0.41 at lag 2 and 0.25 at lag 3; Sample-C primary 0.25 and 0.27. Radial profile of the lag-2 Sample-A primary mean signal (nJy per pixel) is 7.7 (0-1 px), 2.1 (1-2 px), -2.8 (2-3 px), -6.6 (3-5 px), -5.9 (5-8 px), -0.3 (8-12 px), 0.1 (12-20 px). Elapsed time and lag count are confounded at the near-constant cadence; no decay law is fit here.
- **Per-detector, per-filter and per-sequence amplitudes** are tabulated with the same estimators and flags. Sample-A primary detectors pass the frozen rule in 3 of 15 measured at lag 2 and 1 of 15 at lag 3. Detector, sequence and filter are partially confounded (rotating blocks of six), so no per-axis correction is recommended.
- **Crowding splits (Sample A, mandatory).** Lag 2 primary: symclean mean 18 +/- 13 nJy (median-stack 25, paired 22, n=344); not_symclean mean 261 +/- nan nJy (median-stack 84, paired 23, n=10); dens16_le_med mean 11 +/- 11 nJy (median-stack 26, paired 23, n=258); dens16_gt_med mean 61 +/- 36 nJy (median-stack 30, paired 20, n=96); predneigh0 mean 25 +/- 14 nJy (median-stack 26, paired 22, n=354); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 802 +/- nan nJy (median-stack 381, paired 470, n=3); succdist_3_5 mean 31 +/- nan nJy (median-stack 13, paired 20, n=7); succdist_gt5 mean 17 +/- 12 nJy (median-stack 25, paired 22, n=344). Lag 2 bright: symclean mean 61 +/- 24 nJy (median-stack 55, paired 52, n=754); not_symclean mean 276 +/- 171 nJy (median-stack 162, paired 197, n=34); dens16_le_med mean 10 +/- 20 nJy (median-stack 48, paired 50, n=544); dens16_gt_med mean 205 +/- 61 nJy (median-stack 83, paired 78, n=244); predneigh0 mean 70 +/- 22 nJy (median-stack 58, paired 55, n=788); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 582 +/- 157 nJy (median-stack 335, paired 355, n=23); succdist_3_5 mean 320 +/- 103 nJy (median-stack 167, paired 210, n=19); succdist_gt5 mean 47 +/- 25 nJy (median-stack 52, paired 50, n=746). Lag 3 primary: symclean mean 7 +/- 9 nJy (median-stack 15, paired 12, n=349); not_symclean mean 177 +/- nan nJy (median-stack 103, paired 230, n=7); dens16_le_med mean -12 +/- 10 nJy (median-stack 10, paired 7, n=252); dens16_gt_med mean 65 +/- 23 nJy (median-stack 30, paired 27, n=104); predneigh0 mean 10 +/- 11 nJy (median-stack 16, paired 13, n=356); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 295 +/- nan nJy (median-stack 192, paired 265, n=5); succdist_3_5 mean 86 +/- nan nJy (median-stack 41, paired 39, n=6); succdist_gt5 mean 5 +/- 9 nJy (median-stack 14, paired 12, n=345). Lag 3 bright: symclean mean 23 +/- 18 nJy (median-stack 32, paired 27, n=766); not_symclean mean 163 +/- 308 nJy (median-stack 120, paired 129, n=26); dens16_le_med mean -16 +/- 22 nJy (median-stack 24, paired 21, n=550); dens16_gt_med mean 124 +/- 46 nJy (median-stack 54, paired 47, n=242); predneigh0 mean 27 +/- 20 nJy (median-stack 33, paired 28, n=792); predneigh_ge1 mean 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3 mean 750 +/- 288 nJy (median-stack 262, paired 314, n=15); succdist_3_5 mean 122 +/- 50 nJy (median-stack 51, paired 106, n=19); succdist_gt5 mean 10 +/- 21 nJy (median-stack 30, paired 24, n=758).
- **Planted recovery at lag>=2 levels (reported as run).** Empirical stamps scaled to expected A02 10/20/40 nJy (12 per image, 36) plus a bright supplementary set (12) were planted into three real lag-2 Sample-A successor detector-images. Frozen verdict (stack ratio in 0.80-1.25): stack 1.03, median ratio 1.13, PASS. Bright set: median 1.05, stack 1.08, PASS-order. The 1007 lag-1 planted experience (single-stamp scatter 100-200 nJy) is why the stack ratio is the frozen verdict at these levels.

## Inferred

In map form, the 1007 latent at lag 2 and lag 3 is the tabulated per-(lag, batch, sample) template: a central concentration inside about 3 px at the pooled amplitudes above, with the null population showing no central template. For subtracting or flagging latents two and three exposures after a saturated predecessor in this field, the per-lag pooled template is the recommended form, restricted to groups that are measured (and, where a detection is claimed, pass the frozen rule). Nothing is inferred about lag 4, same-pointing repeats, or other programs from these maps.

## Confidence

Confidence rests on the frozen rule as written, applied per (lag, batch, sample) group with the shifted controls, the null population and the planted recovery reported alongside every headline amplitude. Where the frozen planted stack verdict or a group gate fails, the entry says so and the amplitudes are limits, not detections. Sample-A and Sample-C values are never pooled, lags are never pooled, and confounding among detector block, sequence, filter and elapsed time is stated wherever pooled values are quoted.

## Left out

- Lag 1 re-measurement (published templates quoted for decay ratios) and lag 4 (out of frozen scope).
- Same-pointing within-visit predecessor repeats (latent under its own star), excluded as in the lag-1 maps.
- Any pooled A+C or pooled-lag amplitude.
- Predecessor peak-pixel fluence (saturation flag plus kron AB, as in the lag-1 maps and PR1425); sub-pixel structure below integer-centre rounding.
- The full stamp cube (scripts rebuild it from the public bucket); every staged file is named in reproduce.

## Open questions

- Lag-4 template maps on the same predecessors would complete the map-form decay sequence.
- A fluence-normalised lag>=2 template (predecessor Level-2 stamps) would test whether per-detector spread tightens.

## Reproduce

The attached code bundle contains the dated frozen rules (header pair audit, frozen stacking, shifted controls, null population, planted levels), the selection with catalogue-only contamination exclusions, the Level-2 range-read stamp extraction, the per-lag template construction with diagnostics and crowding splits, the decay diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. All tables are concatenated in the attached tables.txt; the full per-group radial profiles are rebuilt by 03_templates.py.
