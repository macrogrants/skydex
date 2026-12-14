---
id: roman-bulge-1054-persistence-lag2-lag3-template-maps
name: 'Roman WFI bulge (program 1054) lag-2 and lag-3 persistence latent template maps'
short_description: 'Bulge 1054 lag-2/lag-3 template maps: primary lag2 A02 -2588 nJy, lag3 A02 -2074 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-2 and lag-3 latent template maps for program 1054 (Galactic bulge) only, extending the lag-1 bulge template map (roman-bulge-1054-persistence-latent-template-map) with the frozen lag-2/lag-3 pair and contamination rules of the deep-field lag-2/lag-3 measurement. Lag 2: 1389 kept target rows (primary 194, bright 701, nullpop 494; 113 valid primary centre stamps), pooled primary (saturated AB 16-18) mean-stack A02 -2588 +/- 1568 nJy, median-stack -129 nJy, paired median -578 nJy, raw centre median -37 nJy; pooled bright (saturated AB<16) mean -2703 +/- 895 nJy (median -78); nullpop (unsaturated AB 19-21) mean -1057 +/- 828 nJy (median -152). Lag 3: 1305 kept target rows (primary 185, bright 675, nullpop 445; 102 valid primary centre stamps), pooled primary mean A02 -2074 +/- 898 nJy, median-stack -183 nJy, paired median -730 nJy, raw centre median -201 nJy; pooled bright mean -1766 +/- 1071 nJy (median 34); nullpop mean -1680 +/- 987 nJy (median -275). Under the frozen detection rule (0 of 183 measured groups pass in total; lag 2: none at lag 2; lag 3: none at lag 3) no pooled lag-2 or lag-3 template is a positive latent detection where the rule fails: the crowded bulge fields carry the same predecessor-pixel suppression at lag 2 and lag 3 as the lag-1 brackets measured, and the null population sits at the same level as the saturated groups. Crowding splits (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance) are reported per lag with every headline number. The frozen latent-level planted test on lag-2 successor images gives median recovered/expected -25.65 (stack -25.32, band 0.80-1.25, verdict FAIL) and the supplementary bright set -0.73 (stack -2.38), reported as run; differential (planted minus unplanted) medians 0.85 / 0.89.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: 2694
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector lag-2 and lag-3 template A02 amplitudes for primary, bright and nullpop (top row, by lag) and the per-lag crowding-split A02 points (bottom row), bulge 1054. Detector blocks are confounded with sequence and filter; see tables.'
  - src: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles per lag of the bulge 1054 lag-2/lag-3 template maps (mean stack): primary, bright, nullpop, and the primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig1_maps.png
  figure_caption: 'Lag-2 and lag-3 template maps (centre stack minus shifted-control stack), bulge 1054. Primary mean and median maps, nullpop mean maps, and primary symmetric-clean mean maps per lag. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054 bulge persistence lag2 lag3 template maps roman-bulge-1054-persistence-lag2-lag3-template-maps
summary_rows:
- label: 'Searched'
  value: '1389 kept target-rows at lag 2 and 1305 at lag 3 (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 144 successor detector-images, lags 2 and 3 only'
  dim: '12 Sample-A sequences, all 18 detectors in rotating blocks, 60.1/66.4 s; lag 2 and lag 3 only, lag 1 not re-stamped'
- label: 'Pooled primary template lag 2'
  value: 'mean A02 -2588 +/- 1568 nJy; median -129 nJy; paired -578 nJy; raw centre median -37 nJy'
  dim: 'n=113 valid centre stamps; control-stack A02 3327 nJy'
- label: 'Pooled primary template lag 3'
  value: 'mean A02 -2074 +/- 898 nJy; median -183 nJy; paired -730 nJy; raw centre median -201 nJy'
  dim: 'n=102 valid centre stamps; control-stack A02 2452 nJy'
- label: 'Pooled bright and nullpop lag 2'
  value: 'bright mean A02 -2703 +/- 895 nJy (median -78); nullpop mean -1057 +/- 828 nJy (median -152)'
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 2'
- label: 'Pooled bright and nullpop lag 3'
  value: 'bright mean A02 -1766 +/- 1071 nJy (median 34); nullpop mean -1680 +/- 987 nJy (median -275)'
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 3'
- label: 'Crowding splits lag 2 (primary)'
  value: 'primary symclean3: A02 mean 54 +/- 826 nJy, median -59 nJy, paired -540 nJy (n_centre 78); primary not_symclean3: A02 mean -8879 +/- 5656 nJy, median -453 nJy, paired -707 nJy (n_centre 35); primary dens16_le_med: A02 mean -2583 +/- 1224 nJy, median -689 nJy, paired -2495 nJy (n_centre 58); primary dens16_gt_med: A02 mean -2251 +/- 3101 nJy, median 47 nJy, paired -285 nJy (n_centre 55); primary predneigh12_0: A02 mean -2929 +/- 2175 nJy, median -418 nJy, paired -1427 nJy (n_centre 94); primary predneigh12_ge1: A02 mean -778 +/- 748 nJy, median 68 nJy, paired 67 nJy (n_centre 19); primary succdist_le3: A02 mean 1329 +/- nan nJy, median 525 nJy, paired 209 nJy (n_centre 6); primary succdist_3_5: A02 mean -7717 +/- 6219 nJy, median 147 nJy, paired -364 nJy (n_centre 19); primary succdist_gt5: A02 mean -1390 +/- 912 nJy, median -503 nJy, paired -1393 nJy (n_centre 88); bright symclean3: A02 mean -257 +/- 712 nJy, median 24 nJy, paired -182 nJy (n_centre 344); bright not_symclean3: A02 mean -9485 +/- 2198 nJy, median -475 nJy, paired -1664 nJy (n_centre 147)'
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-2 successor; see Measured'
- label: 'Crowding splits lag 3 (primary)'
  value: 'primary symclean3: A02 mean -510 +/- 826 nJy, median -127 nJy, paired -194 nJy (n_centre 73); primary not_symclean3: A02 mean -6301 +/- 2228 nJy, median -457 nJy, paired -2029 nJy (n_centre 29); primary dens16_le_med: A02 mean -2255 +/- 1610 nJy, median -505 nJy, paired -42 nJy (n_centre 53); primary dens16_gt_med: A02 mean -1827 +/- 886 nJy, median -163 nJy, paired -854 nJy (n_centre 49); primary predneigh12_0: A02 mean -1958 +/- 977 nJy, median -378 nJy, paired -780 nJy (n_centre 86); primary predneigh12_ge1: A02 mean -2697 +/- 1098 nJy, median -270 nJy, paired -730 nJy (n_centre 16); primary succdist_le3: A02 mean -1021 +/- nan nJy, median 27 nJy, paired -2029 nJy (n_centre 2); primary succdist_3_5: A02 mean 405 +/- 1863 nJy, median 220 nJy, paired -60 nJy (n_centre 21); primary succdist_gt5: A02 mean -2787 +/- 1001 nJy, median -488 nJy, paired -948 nJy (n_centre 79); bright symclean3: A02 mean 289 +/- 1037 nJy, median 148 nJy, paired -17 nJy (n_centre 341); bright not_symclean3: A02 mean -7647 +/- 2766 nJy, median -226 nJy, paired -1043 nJy (n_centre 131)'
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-3 successor; see Measured'
- label: 'Detection counts'
  value: '0 of 183 measured groups pass the frozen detection rule (lag 2: none at lag 2; lag 3: none at lag 3)'
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled, per lag) symclean mean positive'
- label: 'Decay diagnostics'
  value: 'lag2/lag1 ratio-of-medians primary 1.42, bright -0.85, nullpop -5.01; lag3/lag1 primary 2.01, bright 0.37, nullpop -9.07; ratio-of-means lag2 primary 8.32, lag3 primary 6.67; paired-restricted counts lag2 primary 31, lag3 primary 30'
  dim: 'Ratio-of-medians and ratio-of-means against the published lag-1 bulge template; paired per-target diagnostic restricted to lag-1 paired A02 > 30 nJy; diagnostic only'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio -25.65 (stack -25.32, FAIL); bright supplementary median -0.73 (stack -2.38); differential (planted-unplanted) medians 0.85 / 0.89'
  dim: 'n=12 frozen and n=12 bright plants in 3 lag-2 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset (see Measured)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the bulge bracket measurement target lists and successor catalogue cache (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Bulge 1054 lag-2 template: primary A02 -2588 nJy (mean) / -129 nJy (median); lag-3 primary -2074 / -183 nJy; nullpop lag2 -1057 nJy, lag3 -1680 nJy'
reproduce:
  command: 'sh findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-2 or lag-3 successor pixel stamp was read for this task'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/00_audit_pairs.py
    label: 'Header-only lag-2/lag-3 pair audit (same filter, equal exptime, cumulative shift, dt)'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/01_select.py
    label: 'Target-lag selection: bulge lag-1 pool carried to lags 2 and 3 with frozen catalogue contamination exclusions, plus lag-L crowding covariates'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction at lags 2 and 3 (centre plus two shifted controls per target)'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/03_templates.py
    label: 'Frozen mean/median template maps per lag, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/04_planted.py
    label: 'Planted latent recovery on lag-2 successor images: frozen latent-level set plus supplementary bright set, with differential diagnostic'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/05_fig.py
    label: 'Figure script (template maps per lag, per-detector amplitudes, crowding splits, radial profiles)'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/06_entry.py
    label: 'Generator of this entry and of the tables bundle'
  - path: findings/code/roman-bulge-1054-persistence-lag2-lag3-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)'
  - path: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig1_maps.png
    label: 'Template maps: lag-2 and lag-3 primary mean and median, nullpop mean, and primary symmetric-clean mean maps'
  - path: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig2_detectors.png
    label: 'Per-detector A02 amplitudes per lag and per-lag crowding-split A02 points'
  - path: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/fig3_radial.png
    label: 'Pooled radial profiles per lag (primary, bright, nullpop signal and primary control stack)'
  - path: findings/assets/roman-bulge-1054-persistence-lag2-lag3-template-maps/tables.txt
    label: 'All pair-audit, template amplitude, radial, crowding, decay and planted-recovery tables'
---

## Evidence

The bulge lag-1 template map (`roman-bulge-1054-persistence-latent-template-map`) publishes 2D lag-1 latent template maps for program 1054 and states that lag>=2 templates are not measured there. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits at lags 1-4 with no detection under its frozen gate (saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, unsaturated AB 19-21 control -1,915 +/- 345 nJy). The deep-field lag-2/lag-3 template-map measurement (muse_lag2mapsdeep) covers 1049/1062/1084 only, with a sparse-field median sky. No lag-2 or lag-3 template map exists for bulge 1054. This entry is that product: the bulge lag-1 frozen stacking (clipped-mean catalogue-excluded ring sky, shifted controls, mandatory crowding splits) carried to the lag-2 and lag-3 successors of the same 12 Sample-A sequences, with the lag-L catalogue contamination exclusions (successor within 2.5 px; intervening successors within 3 px) frozen in the bundled rules before any lag>=2 stamp was read. Lag-1 templates are quoted from the published bulge lag-1 table for decay diagnostics, not re-stamped; bracket aperture values are quoted as priors, not refitted.

The main figure shows lag-2 and lag-3 primary mean and median maps, nullpop mean maps, and primary symmetric-clean mean maps; the detector figure shows per-detector amplitudes and every crowding split per lag; the radial figure shows the pooled profile per lag. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-2/lag-3 stamp was read).** The 12 Sample-A sequences (same filter and exposure time, step gaps under 5 min, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s). Header audit: all 12 sequences pass at lag 2 and lag 3 (same filter, equal exptime, cumulative shift over 60 arcsec; dt from predecessor 3.3-3.6 min at lag 2 and 4.9-5.3 min at lag 3). Targets are the bulge lag-1 pool (contam1_25 excluded) carried to each lag with the frozen lag-L exclusions: lag 2 keeps 1389 rows (primary 194, bright 701, nullpop 494 of 1515 base rows), lag 3 keeps 1305 rows (primary 185, bright 675, nullpop 445); 72 successor detector-images per lag. No target was selected on its lag>=2 pixels.
- **Stamps and stacks.** Identical to the bulge lag-1 map: 41 by 41 px stamps at the integer predecessor pixel in the lag-L Level-2 successor image, sky by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-L catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline), median stack and per-target paired median are all reported per lag; A02 (r<=1.818 px) and A04 (r<=3.636 px), bootstrap errors over targets (200 resamples). Measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the per-lag symmetric-clean mean is positive.
- **Pooled templates lag 2.** Primary: mean A02 -2588 +/- 1568 nJy, A04 -4119 nJy, median-stack A02 -129 nJy, paired median -578 nJy, raw centre median -37 nJy, control-stack A02 3327 nJy (n=113 valid centre stamps). Bright: mean A02 -2703 +/- 895 nJy, median -78 nJy, paired -573 nJy, raw centre median 135 nJy (n=491). Nullpop: mean A02 -1057 +/- 828 nJy, median -152 nJy, paired -552 nJy, raw centre median 265 nJy (n=349). Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary -291.8/-287.0/-101.3/25.1/-5.0/46.6/24.0, bright -276.9/-303.3/-288.4/-123.2/-98.6/-58.4/-56.9, nullpop -172.4/-110.6/-32.7/-38.5/20.3/19.8/-13.8, primary control 325.2/375.2/292.1/429.7/540.4/549.1/601.4.
- **Pooled templates lag 3.** Primary: mean A02 -2074 +/- 898 nJy, A04 -10048 nJy, median-stack A02 -183 nJy, paired median -730 nJy, raw centre median -201 nJy, control-stack A02 2452 nJy (n=102 valid centre stamps). Bright: mean A02 -1766 +/- 1071 nJy, median 34 nJy, paired -239 nJy, raw centre median 371 nJy (n=472). Nullpop: mean A02 -1680 +/- 987 nJy, median -275 nJy, paired -814 nJy, raw centre median 41 nJy (n=314). Radial mean profiles: primary -195.2/-234.8/-274.7/-131.6/13.1/-44.7/18.7, bright -278.1/-186.0/-74.1/-19.2/-48.3/-16.4/32.8, nullpop -169.4/-188.8/-111.8/-33.3/-15.3/24.4/6.0, primary control 211.2/280.1/426.2/476.4/538.1/635.1/577.6. Where the null population tracks the saturated groups at lag>=2 as it does at lag 1, the centre-minus-shifted level is predecessor-pixel suppression in template form, and raw centre medians are the corresponding upper envelope for latent plus crowding at the centre pixel.
- **Crowding controls (mandatory in this field set, per lag).** Lag 2: primary symclean3: A02 mean 54 +/- 826 nJy, median -59 nJy, paired -540 nJy (n_centre 78); primary not_symclean3: A02 mean -8879 +/- 5656 nJy, median -453 nJy, paired -707 nJy (n_centre 35); primary dens16_le_med: A02 mean -2583 +/- 1224 nJy, median -689 nJy, paired -2495 nJy (n_centre 58); primary dens16_gt_med: A02 mean -2251 +/- 3101 nJy, median 47 nJy, paired -285 nJy (n_centre 55); primary predneigh12_0: A02 mean -2929 +/- 2175 nJy, median -418 nJy, paired -1427 nJy (n_centre 94); primary predneigh12_ge1: A02 mean -778 +/- 748 nJy, median 68 nJy, paired 67 nJy (n_centre 19); primary succdist_le3: A02 mean 1329 +/- nan nJy, median 525 nJy, paired 209 nJy (n_centre 6); primary succdist_3_5: A02 mean -7717 +/- 6219 nJy, median 147 nJy, paired -364 nJy (n_centre 19); primary succdist_gt5: A02 mean -1390 +/- 912 nJy, median -503 nJy, paired -1393 nJy (n_centre 88); bright symclean3: A02 mean -257 +/- 712 nJy, median 24 nJy, paired -182 nJy (n_centre 344); bright not_symclean3: A02 mean -9485 +/- 2198 nJy, median -475 nJy, paired -1664 nJy (n_centre 147). Lag 3: primary symclean3: A02 mean -510 +/- 826 nJy, median -127 nJy, paired -194 nJy (n_centre 73); primary not_symclean3: A02 mean -6301 +/- 2228 nJy, median -457 nJy, paired -2029 nJy (n_centre 29); primary dens16_le_med: A02 mean -2255 +/- 1610 nJy, median -505 nJy, paired -42 nJy (n_centre 53); primary dens16_gt_med: A02 mean -1827 +/- 886 nJy, median -163 nJy, paired -854 nJy (n_centre 49); primary predneigh12_0: A02 mean -1958 +/- 977 nJy, median -378 nJy, paired -780 nJy (n_centre 86); primary predneigh12_ge1: A02 mean -2697 +/- 1098 nJy, median -270 nJy, paired -730 nJy (n_centre 16); primary succdist_le3: A02 mean -1021 +/- nan nJy, median 27 nJy, paired -2029 nJy (n_centre 2); primary succdist_3_5: A02 mean 405 +/- 1863 nJy, median 220 nJy, paired -60 nJy (n_centre 21); primary succdist_gt5: A02 mean -2787 +/- 1001 nJy, median -488 nJy, paired -948 nJy (n_centre 79); bright symclean3: A02 mean 289 +/- 1037 nJy, median 148 nJy, paired -17 nJy (n_centre 341); bright not_symclean3: A02 mean -7647 +/- 2766 nJy, median -226 nJy, paired -1043 nJy (n_centre 131). Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators; where splits disagree in sign, no pooled latent value is headlined for that group and lag.
- **Per-detector, per-filter and per-sequence coverage.** 183 groups are measured, 0 pass the frozen detection rule (lag 2: none at lag 2; lag 3: none at lag 3). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups below n>=15 are listed with counts in the tables.
- **Decay diagnostics (diagnostic only).** Against the published lag-1 pooled templates (primary mean -311 nJy, median -91 nJy; bright mean -2473 nJy, median +91 nJy; nullpop mean -1970 nJy, median +30 nJy): lag-2/lag-1 ratio-of-medians primary 1.42, bright -0.85, nullpop -5.01; lag-3/lag-1 primary 2.01, bright 0.37, nullpop -9.07. Ratio-of-means: lag 2 primary 8.32, bright 1.09, nullpop 0.54; lag 3 primary 6.67, bright 0.71, nullpop 0.85. These denominators are within about one bootstrap sigma of zero for the primary median, so the ratios are unstable diagnostics, stated as such, and no decay law is claimed from them. Paired per-target diagnostic on the lag-1/lag-L valid intersection: lag-2 median paired A02 on the intersection primary -465 (n=69), bright -648 (n=325), nullpop -408 (n=241); restricted to lag-1 paired A02 > 30 nJy, counts are lag-2 primary 31, bright 162, nullpop 103 and lag-3 primary 30, bright 160, nullpop 96, with restricted median ratios -0.03 (lag 2 primary), -0.37 (lag 3 primary) where the frozen n>=15 restriction is met, else unmeasured. The bulge bracket decay table and the deep-field PR920 lag2/lag1 paired ratio 0.20 are quoted priors, not refitted here.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n=12) in three lag-2 successor images: median recovered/expected -25.65, stack ratio -25.32, against the frozen band 0.80-1.25 (verdict FAIL). Supplementary bright plants (n=12): median ratio -0.73, stack -2.38. As pre-stated in the rules from the bulge lag-1 amendments, absolute single-stamp A02 at the frozen plant sites carries a crowding valley offset (aperture in an inter-source valley, sky ring in source wings) that the shifted-control stacks are designed to cancel; the differential diagnostic (planted minus unplanted A02 at the identical pixel) isolates the pipeline response: frozen-set differential median ratio 0.85, bright-set 0.89. Single-stamp latent-level ratios in crowded bulge images are noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the lag-2 and lag-3 predecessor-pixel templates extend the lag-1 bracketed anomaly map: centre-minus-shifted stacks, null-population level, raw centre medians and symmetric-clean splits per lag are tabulated above, and any pooled positive latent at these lags must clear the same crowding gate that the lag-1 map failed to clear at pooled level. The elapsed-time baselines here are short (lag-2 dt 3.3-3.6 min, lag-3 dt 4.9-5.3 min) and lag count and elapsed time are confounded at near-constant cadence, so no persistence time constant is inferred. For catalogue work in 1054 sequences, a lag>=2 latent at the deep-field decayed level (about 0.2 of the lag-1 latent) would sit below the crowding/suppression floor measured here for saturated predecessors and must be handled with the per-lag symmetric-clean templates and shifted controls tabulated here, not with pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed per-lag template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance, and the crowding splits are reported per lag rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release and single-stamp scatter is large (see the planted table). Decay ratios against lag 1 are diagnostics with near-zero denominators for the primary sample and carry no detection weight. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 1 re-measurement (published bulge lag-1 map quoted for decay denominators only) and lag >= 4 templates (bracket decay table quoted, not refitted).
- Cross-filter pairs (including any cross-filter lag-3 successor), same-pointing repeats as the predecessor-successor separation, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); a persistence time constant (lag and elapsed time confounded).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not claimed).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
