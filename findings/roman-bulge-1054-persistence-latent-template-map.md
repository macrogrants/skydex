---
id: roman-bulge-1054-persistence-latent-template-map
name: 'Roman WFI bulge (program 1054) lag-1 persistence latent template maps'
short_description: 'Bulge 1054 lag-1 latent template maps: primary A02 -311 nJy, bright -2473 nJy, nullpop -1970 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps for program 1054 (Galactic bulge) only, from the 12 lag-1 pairs of the bulge bracket sample (1515 targets, 110 valid primary centre stamps, 433 valid bright centre stamps, 349 valid null-population centre stamps). Pooled primary (saturated AB 16-18) mean-stack A02 is -311 +/- 1440 nJy with median-stack A02 -91 nJy, paired per-target median -276 nJy and raw centre median -110 nJy; pooled bright (saturated AB<16) mean A02 is -2473 +/- 756 nJy (median 91 nJy, paired -88 nJy, raw centre median 225 nJy); the unsaturated AB 19-21 null population gives mean A02 -1970 +/- 772 nJy (median 30 nJy, raw centre median 268 nJy), so the null population sits at the same predecessor-pixel level as the saturated groups, exactly as the frozen bulge brackets predicted (-1,915 +/- 345 nJy diff-of-medians for AB 19-21 and -2,278 +/- 423 nJy for saturated AB<19). Under the frozen detection rule (1 of 91 measured groups pass, the single pass being sequence S3 bright) the pooled bulge template is a bracketed predecessor-pixel anomaly map, not a pooled positive latent detection: raw centre medians bound latent plus crowding at the centre pixel, while centre-minus-shifted stacks measure the suppression. Crowding splits are reported with every headline number (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance); in the most crowded fields of the release these splits, not the pooled stack alone, carry the interpretation. The frozen latent-level planted test gives median recovered/expected -27.40 (stack -19.56, band 0.80-1.25) and the supplementary bright set -10.16 (stack -1.61), reported as run.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: 1515
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig2_detectors.png
    label: 'Per-detector lag-1 template A02 amplitudes for primary, bright and nullpop (top) and the crowding-split A02 points (bottom), bulge 1054. Detector blocks are confounded with sequence and filter; see tables.'
  - src: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig3_radial.png
    label: 'Pooled radial profiles of the bulge 1054 lag-1 template maps (mean stack): primary, bright, nullpop, and the primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig1_maps.png
  figure_caption: 'Lag-1 template maps (centre stack minus shifted-control stack), bulge 1054. Pooled mean and median maps for the primary (saturated AB 16-18), bright (saturated AB<16) and nullpop (unsaturated AB 19-21) samples, plus primary symmetric-clean and not-symmetric-clean mean maps. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054 bulge persistence latent template map roman-bulge-1054-persistence-latent-template-map
summary_rows:
- label: 'Searched'
  value: '1515 targets (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 72 successor detector-images, lag 1 only'
  dim: '12 Sample-A lag-1 pairs from the bulge bracket measurement, all 18 detectors in rotating blocks, 60.1/66.4 s'
- label: 'Pooled primary template'
  value: 'mean A02 -311 +/- 1440 nJy; median -91 nJy; paired -276 nJy; raw centre median -110 nJy'
  dim: 'n=110 valid centre stamps; control-stack A02 1769 nJy; normalised -0.0008824190180248498 +/- 0.0012229498104863342'
- label: 'Pooled bright template'
  value: 'mean A02 -2473 +/- 756 nJy; median 91 nJy; paired -88 nJy; raw centre median 225 nJy'
  dim: 'n=433 valid centre stamps; saturated AB<16'
- label: 'Null population'
  value: 'mean A02 -1970 +/- 772 nJy; median 30 nJy; paired -418 nJy; raw centre median 268 nJy'
  dim: 'n=349 valid centre stamps; unsaturated AB19-21, the suppression control'
- label: 'Crowding splits (primary)'
  value: 'primary symclean3: A02 mean 1193 +/- 2064 nJy, median -108 nJy, paired median 56 nJy (n_centre 73); primary not_symclean3: A02 mean -3326 +/- 1165 nJy, median -399 nJy, paired median -832 nJy (n_centre 37); primary dens16_le_med: A02 mean -2786 +/- 1008 nJy, median -614 nJy, paired median -180 nJy (n_centre 48); primary dens16_gt_med: A02 mean 1606 +/- 2118 nJy, median -62 nJy, paired median -345 nJy (n_centre 62); primary predneigh12_0: A02 mean -138 +/- 1709 nJy, median -335 nJy, paired median -253 nJy (n_centre 86); primary predneigh12_ge1: A02 mean -946 +/- 418 nJy, median -109 nJy, paired median -311 nJy (n_centre 24); primary succdist_le3: A02 mean 175 +/- nan nJy, median 262 nJy, paired median 111 nJy (n_centre 3); primary succdist_3_5: A02 mean 106 +/- 1332 nJy, median 38 nJy, paired median 40 nJy (n_centre 23); primary succdist_gt5: A02 mean -515 +/- 1667 nJy, median -347 nJy, paired median -578 nJy (n_centre 84); bright symclean3: A02 mean -858 +/- 722 nJy, median 146 nJy, paired median 229 nJy (n_centre 295); bright not_symclean3: A02 mean -7275 +/- 1735 nJy, median -265 nJy, paired median -1648 nJy (n_centre 138)'
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits; see Measured'
- label: 'Detection counts'
  value: '1 of 91 measured groups pass the frozen detection rule (seq_pooled S3 (bright): mean A02 747 +/- 234 nJy, median 439 nJy, paired 817 nJy, control -202 nJy, n_centre 38); all 18 per-detector primary groups are unmeasured (n<15)'
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled) symclean mean positive'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio -27.40 (stack -19.56); bright supplementary median -10.16 (stack -1.61); differential (planted-unplanted) medians 0.90 / 0.88'
  dim: 'n=12 frozen and n=12 bright plants in 3 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the bulge bracket measurement target lists and successor catalogue cache (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Bulge 1054 lag-1 template: primary A02 -311 nJy (mean) / -91 nJy (median); nullpop -1970 nJy'
reproduce:
  command: 'sh findings/code/roman-bulge-1054-persistence-latent-template-map/run_all.sh'
  files:
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any successor pixel stamp was read for this task'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/01_select.py
    label: 'Target selection from the bulge bracket Sample-A lag-1 pairs, plus successor-catalogue crowding covariates'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/03_templates.py
    label: 'Frozen mean/median template maps, aperture amplitudes, bootstrap errors, crowding splits and detection rule'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/04_planted.py
    label: 'Planted latent recovery: frozen latent-level set plus supplementary bright set'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, crowding splits, radial profiles)'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/06_entry.py
    label: 'Generator of this entry and of the tables bundle'
  - path: findings/code/roman-bulge-1054-persistence-latent-template-map/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)'
  - path: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig1_maps.png
    label: 'Template maps: pooled mean and median for primary, bright and nullpop, plus primary symclean and not-symclean'
  - path: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig2_detectors.png
    label: 'Per-detector A02 amplitudes and crowding-split A02 points'
  - path: findings/assets/roman-bulge-1054-persistence-latent-template-map/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-bulge-1054-persistence-latent-template-map/tables.txt
    label: 'All template amplitude, radial, crowding, coverage and planted-recovery tables'
---

## Evidence

The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`) publishes 2D lag-1 latent template maps for programs 1049, 1062 and 1084. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits for program 1054 at lags 1-4 and finds no detection under its frozen gate: saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, with the unsaturated AB 19-21 control at the same level (-1,915 +/- 345 nJy). Neither product is a bulge template map: no stacked 2D predecessor-pixel image, radial profile or map amplitude exists for program 1054. This entry is that map product, built on the bulge bracket Sample-A lag-1 pairs and targets (read-only, not re-selected on successor pixels) with the deep-field stacking method adapted by the bulge frozen sky estimator (clipped-mean ring excluding successor catalogue sources) and with crowding splits treated as headline results. Aperture brackets from the earlier measurement are quoted for comparison, not refitted.

The main figure shows pooled mean and median maps for the primary, bright and null-population samples and the primary symmetric-clean contrast; the detector figure shows per-detector amplitudes and every crowding split; the radial figure shows the pooled profile. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any successor stamp was read for this task).** Lag 1 only: the 12 Sample-A pairs (same filter and exposure time, gaps about 1.6-2.3 min, shifts 237-1470 arcsec, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s), targets with the frozen lag-1 contamination exclusion applied. Primary is saturated AB 16-18 (214 targets, 110 valid centre stamps), bright is saturated AB<16 (741 targets, 433 valid), and the frozen null population is unsaturated AB 19-21 (560 targets, 349 valid). No target was selected on its successor pixels.
- **Stamps and stacks.** 41 by 41 px stamps at the integer predecessor pixel in the Level-2 successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and catalogue-source pixels (the bulge frozen estimator), with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline as in the deep maps), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the symmetric-clean mean is positive.
- **Pooled templates.** Primary: mean A02 -311 +/- 1440 nJy, A04 1268 nJy, median-stack A02 -91 nJy, paired median -276 nJy, raw centre median -110 nJy, control-stack A02 1769 nJy, normalised -0.0008824190180248498 +/- 0.0012229498104863342. Bright: mean A02 -2473 +/- 756 nJy, median 91 nJy, paired -88 nJy, raw centre median 225 nJy. Nullpop: mean A02 -1970 +/- 772 nJy, median 30 nJy, paired -418 nJy, raw centre median 268 nJy. Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary -147.8/-20.4/37.6/72.5/110.3/159.9/15.9, bright -200.0/-284.1/-153.1/-215.4/-163.1/-104.0/-50.9, nullpop -210.9/-219.9/-139.7/68.5/46.8/-6.5/-23.9, primary control 229.1/192.5/258.8/368.3/456.5/494.7/526.7. The null population tracking the saturated groups at the same negative centre-minus-shifted level is the template-map form of the bracket result: predecessor pixels in these crowded fields carry a suppression anomaly of order 1-2 microJy in aperture sums, and raw centre medians (tabulated above) are the corresponding upper envelope for latent plus crowding at the centre pixel. No positive latent template is claimed where the frozen rule fails.
- **Crowding controls (mandatory in this field set).** primary symclean3: A02 mean 1193 +/- 2064 nJy, median -108 nJy, paired median 56 nJy (n_centre 73); primary not_symclean3: A02 mean -3326 +/- 1165 nJy, median -399 nJy, paired median -832 nJy (n_centre 37); primary dens16_le_med: A02 mean -2786 +/- 1008 nJy, median -614 nJy, paired median -180 nJy (n_centre 48); primary dens16_gt_med: A02 mean 1606 +/- 2118 nJy, median -62 nJy, paired median -345 nJy (n_centre 62); primary predneigh12_0: A02 mean -138 +/- 1709 nJy, median -335 nJy, paired median -253 nJy (n_centre 86); primary predneigh12_ge1: A02 mean -946 +/- 418 nJy, median -109 nJy, paired median -311 nJy (n_centre 24); primary succdist_le3: A02 mean 175 +/- nan nJy, median 262 nJy, paired median 111 nJy (n_centre 3); primary succdist_3_5: A02 mean 106 +/- 1332 nJy, median 38 nJy, paired median 40 nJy (n_centre 23); primary succdist_gt5: A02 mean -515 +/- 1667 nJy, median -347 nJy, paired median -578 nJy (n_centre 84); bright symclean3: A02 mean -858 +/- 722 nJy, median 146 nJy, paired median 229 nJy (n_centre 295); bright not_symclean3: A02 mean -7275 +/- 1735 nJy, median -265 nJy, paired median -1648 nJy (n_centre 138). Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators for every split; where splits disagree in sign, no pooled latent value is headlined for that group. The symmetric-clean map in the main figure is the cleanest template this sample supports, and the not-symmetric-clean map shows the crowding contribution that the bracket measurement quantified (symclean DOM -1,120 nJy versus not-symclean -6,578 nJy for saturated AB<19 there).
- **Per-detector, per-filter and per-sequence coverage.** 91 groups are measured, 1 pass the frozen detection rule: seq_pooled S3 (bright): mean A02 747 +/- 234 nJy, median 439 nJy, paired 817 nJy, control -202 nJy, n_centre 38. That single pass is one sequence-level bright group (S3, F087, detectors 1-6) out of 91 measured groups and does not survive pooling: the pooled bright, primary and nullpop templates all fail, and the pooled bright symmetric-clean mean is negative (see crowding splits above). It is reported as run, with the multiple-groups caveat stated here, and is not claimed as a latent detection for the bulge sample. All 18 per-detector primary groups are unmeasured individually (at most 12 valid centre stamps each, below the frozen n>=15 threshold; raw mean values are tabulated with counts and no bootstrap sigma). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so pooled per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups are mostly below the n>=15 threshold individually and are listed with counts in the tables.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n=12) in three real successor images: median recovered/expected -27.40, stack ratio -19.56, against the frozen band 0.80-1.25. Supplementary bright plants (n=12): median ratio -10.16, stack -1.61. The frozen-set verdict is FAIL and the bright-set stack ratio is reported above as run. The absolute planted aperture sums cluster near -3,000 nJy almost independent of planted flux: at the frozen plant sites (>=25 px from any catalogue source) the aperture sits in an inter-source valley while the sky ring still contains source wings, a crowding offset of thousands of nJy that the shifted-control stacks are designed to cancel. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code; amendment v3 in the rules) isolates the pipeline response: frozen-set differential median ratio 0.90, bright-set 0.88. Single-stamp latent-level ratios in crowded bulge images are therefore noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the usable lag-1 predecessor-pixel template is a bracketed anomaly map: the centre-minus-shifted stacks measure suppression (negative A02 where the frozen rule is applied as written), the raw centre medians bound latent plus crowding from above at the centre pixel, and the symmetric-clean split is the least crowding-contaminated centre estimate this sample supports. The unsaturated null population carrying the same anomaly level means saturation is not the operative predictor of the centre-pixel offset in these fields at the 1-2 microJy level — the predecessor pixel itself, crowded or not, is offset. For catalogue work in 1054 sequences, latents at the deep-field level (about 1.5e-4 of predecessor flux) would sit well below this crowding/suppression floor for saturated AB<16 predecessors and must be handled with the symmetric-clean templates and shifted controls tabulated here, not with the pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance and tracks the saturated groups as the earlier brackets predicted, and the crowding splits are reported rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release, single-stamp scatter is large (see the planted table), and pooled detector values are confounded with sequence and filter. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 2-4 templates (lag-1 map product only; the bracket decay table is quoted, not refitted).
- Cross-filter pairs, same-pointing repeats, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
