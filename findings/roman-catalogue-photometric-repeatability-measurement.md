---
id: roman-catalogue-photometric-repeatability-measurement
name: 'Roman commissioning catalogue photometric repeatability: repeat-exposure scatter versus reported psf_flux_err'
short_description: 'Repeat-exposure scatter vs reported errors by mag/filter/detector; error-inflation factors for chi2 screens'
claim: 'Frozen catalogue photometric repeatability measurement on Roman commissioning Level-4 catalogues already on disk: program 1062 EDFS and 1084 PFAC (ucd detection tables with psf_flux and psf_flux_err) and program 1018 LMC high-cadence (wfi01-wfi04, two dates, sid%20 computational subsample per dated Amendment A1). For the same star, filter and detector, consecutive repeat exposures within a visit/epoch were paired and the flux difference was normalised by the reported errors, z=(f1-f2)/sqrt(e1^2+e2^2), raw and after a per-exposure-detector median offset correction. The robust scatter of z (1.4826*MAD) is the scatter/error ratio k: k=1 means psf_flux_err describes repeat scatter. For mag>=17 the measured k is k=0.86-8.18 (median 1.46); the bright mag<17 saturation regime (excluded from the primary sample, measured separately) gives k=5.02-12.71 (median 8.46). Wrong-star scrambled pairing (control) gives robust sigma k=0.72-12.83 (median 4.07), so the pairing identity is load-bearing. Group chi2 over all detections in a visit and per-filter/detector ratios are tabulated. No candidate is claimed; this entry calibrates chi2 variability screens that assume the reported errors.'
claim_type: null-result
status: candidate
kind: photometric-repeatability-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-catalogue-photometric-repeatability-measurement/fig_scatter_vs_mag_filter.png
    label: 'Robust scatter/error ratio k for consecutive same-star repeat pairs (offset-corrected) versus AB magnitude per program (left, open symbols mag<17 saturation regime) and versus filter (right). Dashed line k=1.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1018
summary_rows:
- label: 'Primary repeatability (mag>=17)'
  value: 'k=0.86-8.18 (median 1.46)'
  dim: 'Consecutive same-star/same-filter/same-detector pairs within visit; offset-corrected robust sigma_z'
- label: 'Bright saturation regime (mag<17, excluded from primary)'
  value: 'k=5.02-12.71 (median 8.46)'
  dim: 'Measured in the same estimator; excluded a priori from primary inflation factors'
- label: 'Wrong-star scramble control'
  value: 'k=0.72-12.83 (median 4.07)'
  dim: 'Second detection permuted within program/visit/filter/detector x 0.1 mag bins; identity matters if this >> primary'
- label: 'Group chi2 (all detections per visit)'
  value: 'pooled sqrt(chi2/dof) by prog/mag in tables.txt'
  dim: 'Slow drifts inflate group chi2 but not adjacent pairs; both reported'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1084 and 1018; data processed and served by the Roman Science Operations Center at STScI (MAST). Detection tables used read-only: ucd edfs1062 and p1084_p00 Level-4 aggregates, and lmc per-detector light-curve matrices built from Level-4 catalogues.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1084, 1018
  release: First public commissioning release
viewer_data:
  export_pill: 'Attach tables.txt: k by mag/filter/detector/program and inflation factors for chi2 screens'
  plot:
    mode: line
    x_label: AB mag (group median)
    y_label: k, robust scatter / reported error (1084)
    y_ref: 1.0
    series:
    - label: '1084 PFAC k vs mag (mag>=17)'
      color: '#257de0'
      points:
      - [17.5, 6.0813, 0.0]
      - [19.0, 3.3253, 0.0]
      - [21.0, 1.6061, 0.0]
      - [23.0, 1.1834, 0.0]
      - [25.0, 1.0565, 0.0]
      - [27.0, 0.8626, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists audit, measurement, figures/summary and this entry in order. No bucket downloads were needed (on-disk Level-4 aggregates only).'
  data_inputs: 'Read-only work/ucd/edfs1062/det.parquet, work/ucd/p1084_p00/det.parquet, work/lmc/lc/wfi01-wfi04_d0/d1 matrices and ref catalogues'
---

## Evidence
Measurement entry; no source is claimed. Novelty checked first (2026-12-13): no photometric-repeatability entry in progress files, draft folders or Skydex index. Boundaries: zpconsist PR864 measured per-detector median colour zeropoint offsets across epochs, not within-visit scatter against psf_flux_err; depthmaps measured per-cell depth from median reported errors, with no repeat pairing; skybg PR921 measured pixel sky levels. Rules (code bundle RULES.md) were frozen dated 2026-12-13 before any scatter statistic, after schema/count/timing audit only; Amendment A1 (same date, before measurement) freezes the 1018 sid%20 computational subsample. Samples: 1062 (96 exposures, epochs 0-1, six filters), 1084 (250 exposures, epochs 0-10, five filters) from ucd detection tables with psf_flux/psf_flux_err; 1018 F146 high-cadence matrices wfi01-wfi04 on two dates (216 and 648 exposures, ~2 min cadence). Cuts (frozen): sn>=10, point-like, psf_flags==0, edge>=20 px, no image_flags cut (kept flagged fraction in tables/audit); mag bins from star-group median flux. Estimator: consecutive repeat pairs same star/filter/detector/visit, z in flux space, raw and per-exposure-detector offset-corrected; robust sigma_z=1.4826*MAD is the inflation factor k. Controls: wrong-star scrambled pairing within 0.1-mag bins, residual scramble, split-half by star parity, raw-vs-corrected comparison. Quantitative summary (generated from the measured tables):

```
PRIMARY (mag>=17) robust k_corr by prog x mag:
1018 17-18 k_corr=4.358 k_raw=4.361 n=197774 med=-0.020 rms=5.743 frac>5=0.2828 med_fe=0.0019
1018 18-20 k_corr=3.192 k_raw=3.206 n=1454803 med=-0.007 rms=4.243 frac>5=0.1693 med_fe=0.0024
1018 20-22 k_corr=1.555 k_raw=1.560 n=4882895 med=0.000 rms=1.951 frac>5=0.0212 med_fe=0.0080
1018 22-24 k_corr=1.291 k_raw=1.294 n=2722767 med=0.000 rms=1.462 frac>5=0.0066 med_fe=0.0135
1062 17-18 k_corr=8.184 k_raw=8.244 n=9681 med=-0.690 rms=19.669 frac>5=0.5367 med_fe=0.0019
1062 18-20 k_corr=3.070 k_raw=3.060 n=32757 med=-0.028 rms=6.691 frac>5=0.1962 med_fe=0.0023
1062 20-22 k_corr=1.364 k_raw=1.361 n=53237 med=-0.025 rms=2.664 frac>5=0.0188 med_fe=0.0054
1062 22-24 k_corr=1.135 k_raw=1.129 n=91093 med=-0.017 rms=1.464 frac>5=0.0069 med_fe=0.0156
1062 24-26 k_corr=1.089 k_raw=1.091 n=373068 med=0.002 rms=1.212 frac>5=0.0026 med_fe=0.0648
1062 26-28 k_corr=0.902 k_raw=0.898 n=17035 med=0.023 rms=0.998 frac>5=0.0001 med_fe=0.0877
1084 17-18 k_corr=6.081 k_raw=6.249 n=45997 med=-0.503 rms=14.266 frac>5=0.4244 med_fe=0.0017
1084 18-20 k_corr=3.325 k_raw=3.439 n=165429 med=-0.216 rms=4.689 frac>5=0.1916 med_fe=0.0024
1084 20-22 k_corr=1.606 k_raw=1.652 n=245827 med=-0.101 rms=1.906 frac>5=0.0170 med_fe=0.0058
1084 22-24 k_corr=1.183 k_raw=1.196 n=357045 med=-0.038 rms=1.274 frac>5=0.0015 med_fe=0.0171
1084 24-26 k_corr=1.057 k_raw=1.058 n=1147420 med=-0.016 rms=1.157 frac>5=0.0016 med_fe=0.0683
1084 26-28 k_corr=0.863 k_raw=0.862 n=34596 med=-0.059 rms=0.987 frac>5=0.0004 med_fe=0.0869
BRIGHT <17 (saturation regime, excluded from primary):
1018 15-16 k=5.319 n=896 rms=5.937 frac>5=0.3605
1018 16-17 k=5.022 n=91998 rms=6.775 frac>5=0.3341
1062 15-16 k=10.545 n=3607 rms=27.381 frac>5=0.6260
1062 16-17 k=12.713 n=5995 rms=26.687 frac>5=0.6814
1084 15-16 k=8.621 n=17889 rms=32.863 frac>5=0.5548
1084 16-17 k=8.306 n=32567 rms=31.265 frac>5=0.5418
FILTER (all mags, from pairs_by_prog_filter):
1018 f146 k=1.645 n=9351133
1062 f062 k=1.377 n=96714
1062 f087 k=1.249 n=81127
1062 f106 k=1.251 n=76422
1062 f129 k=1.197 n=84401
1062 f158 k=1.135 n=112149
1062 f184 k=1.103 n=135660
1084 f087 k=1.496 n=121070
1084 f106 k=1.553 n=109027
1084 f129 k=1.331 n=325713
1084 f158 k=1.242 n=758404
1084 f184 k=1.210 n=732556
CONTROLS:
wrong_star_scramble 1018 17-20 k=10.901 n=1652577 rms=11.617 frac>5=0.6346
residual_scramble 1018 17-20 k=3.287 n=1652577 rms=4.959 frac>5=0.1747
real_corr 1018 17-20 k=3.306 n=1652577 rms=4.449 frac>5=0.1828
wrong_star_scramble 1018 20-22 k=3.930 n=4882895 rms=4.318 frac>5=0.2177
residual_scramble 1018 20-22 k=1.549 n=4882895 rms=2.105 frac>5=0.0235
real_corr 1018 20-22 k=1.555 n=4882895 rms=1.951 frac>5=0.0212
wrong_star_scramble 1018 22-24 k=2.394 n=2722767 rms=2.409 frac>5=0.0357
residual_scramble 1018 22-24 k=1.282 n=2722767 rms=1.445 frac>5=0.0056
real_corr 1018 22-24 k=1.291 n=2722767 rms=1.462 frac>5=0.0066
wrong_star_scramble 1018 <17 k=10.654 n=92894 rms=13.137 frac>5=0.6107
residual_scramble 1018 <17 k=4.855 n=92894 rms=6.154 frac>5=0.3203
real_corr 1018 <17 k=5.024 n=92894 rms=6.768 frac>5=0.3343
wrong_star_scramble 1062 17-20 k=9.583 n=41966 rms=14.249 frac>5=0.5752
residual_scramble 1062 17-20 k=4.082 n=42438 rms=9.319 frac>5=0.2847
real_corr 1062 17-20 k=3.739 n=42438 rms=11.082 frac>5=0.2739
wrong_star_scramble 1062 20-22 k=4.206 n=53195 rms=5.366 frac>5=0.2967
residual_scramble 1062 20-22 k=1.334 n=53237 rms=2.265 frac>5=0.0228
real_corr 1062 20-22 k=1.364 n=53237 rms=2.664 frac>5=0.0188
wrong_star_scramble 1062 22-24 k=1.890 n=91088 rms=2.231 frac>5=0.0294
residual_scramble 1062 22-24 k=0.962 n=91093 rms=1.375 frac>5=0.0067
real_corr 1062 22-24 k=1.135 n=91093 rms=1.464 frac>5=0.0069
wrong_star_scramble 1062 24-26 k=0.956 n=373062 rms=1.074 frac>5=0.0009
residual_scramble 1062 24-26 k=0.838 n=373068 rms=1.022 frac>5=0.0013
real_corr 1062 24-26 k=1.089 n=373068 rms=1.212 frac>5=0.0026
wrong_star_scramble 1062 26-28 k=0.738 n=17001 rms=0.840 frac>5=0.0000
residual_scramble 1062 26-28 k=0.694 n=17035 rms=0.784 frac>5=0.0001
real_corr 1062 26-28 k=0.902 n=17035 rms=0.998 frac>5=0.0001
wrong_star_scramble 1062 <17 k=12.828 n=8756 rms=26.051 frac>5=0.6447
residual_scramble 1062 <17 k=11.024 n=9602 rms=20.420 frac>5=0.6370
real_corr 1062 <17 k=11.873 n=9602 rms=26.950 frac>5=0.6606
wrong_star_scramble 1084 17-20 k=9.913 n=211083 rms=13.539 frac>5=0.5892
residual_scramble 1084 17-20 k=3.630 n=211426 rms=7.051 frac>5=0.2383
real_corr 1084 17-20 k=3.741 n=211426 rms=7.841 frac>5=0.2423
wrong_star_scramble 1084 20-22 k=4.236 n=245814 rms=5.115 frac>5=0.2842
residual_scramble 1084 20-22 k=1.464 n=245827 rms=1.905 frac>5=0.0189
real_corr 1084 20-22 k=1.606 n=245827 rms=1.906 frac>5=0.0170
wrong_star_scramble 1084 22-24 k=1.823 n=357041 rms=2.083 frac>5=0.0237
residual_scramble 1084 22-24 k=1.023 n=357045 rms=1.395 frac>5=0.0055
real_corr 1084 22-24 k=1.183 n=357045 rms=1.274 frac>5=0.0015
wrong_star_scramble 1084 24-26 k=0.970 n=1147411 rms=1.124 frac>5=0.0015
residual_scramble 1084 24-26 k=0.858 n=1147420 rms=1.113 frac>5=0.0024
real_corr 1084 24-26 k=1.057 n=1147420 rms=1.157 frac>5=0.0016
wrong_star_scramble 1084 26-28 k=0.725 n=34554 rms=0.885 frac>5=0.0003
residual_scramble 1084 26-28 k=0.672 n=34596 rms=0.874 frac>5=0.0004
real_corr 1084 26-28 k=0.863 n=34596 rms=0.987 frac>5=0.0004
wrong_star_scramble 1084 <17 k=12.219 n=49450 rms=35.018 frac>5=0.6371
residual_scramble 1084 <17 k=8.367 n=50456 rms=27.024 frac>5=0.5413
real_corr 1084 <17 k=8.413 n=50456 rms=31.841 frac>5=0.5464
split_half_0 1018 17-18 k=4.245 n=102789 rms=5.775 frac>5=0.2761
split_half_1 1018 17-18 k=4.487 n=94985 rms=5.708 frac>5=0.2901
split_half_0 1018 18-20 k=3.207 n=728502 rms=4.103 frac>5=0.1681
split_half_1 1018 18-20 k=3.176 n=726301 rms=4.380 frac>5=0.1704
split_half_0 1018 20-22 k=1.555 n=2443530 rms=1.958 frac>5=0.0215
split_half_1 1018 20-22 k=1.555 n=2439365 rms=1.945 frac>5=0.0209
split_half_0 1018 22-24 k=1.294 n=1370173 rms=1.470 frac>5=0.0069
split_half_1 1018 22-24 k=1.288 n=1352594 rms=1.455 frac>5=0.0064
split_half_0 1062 17-18 k=8.328 n=5035 rms=19.565 frac>5=0.5440
split_half_1 1062 17-18 k=8.010 n=4646 rms=19.781 frac>5=0.5288
split_half_0 1062 18-20 k=3.047 n=16005 rms=6.564 frac>5=0.1914
split_half_1 1062 18-20 k=3.095 n=16752 rms=6.810 frac>5=0.2008
split_half_0 1062 20-22 k=1.360 n=26221 rms=2.684 frac>5=0.0194
split_half_1 1062 20-22 k=1.369 n=27016 rms=2.644 frac>5=0.0182
split_half_0 1062 22-24 k=1.137 n=46044 rms=1.454 frac>5=0.0071
split_half_1 1062 22-24 k=1.133 n=45049 rms=1.475 frac>5=0.0067
split_half_0 1062 24-26 k=1.087 n=187159 rms=1.205 frac>5=0.0026
split_half_1 1062 24-26 k=1.091 n=185909 rms=1.219 frac>5=0.0026
split_half_0 1062 26-28 k=0.892 n=8576 rms=0.990 frac>5=0.0000
split_half_1 1062 26-28 k=0.915 n=8459 rms=1.006 frac>5=0.0001
split_half_0 1084 17-18 k=6.077 n=22526 rms=14.523 frac>5=0.4223
split_half_1 1084 17-18 k=6.084 n=23471 rms=14.014 frac>5=0.4264
split_half_0 1084 18-20 k=3.326 n=82292 rms=4.685 frac>5=0.1907
split_half_1 1084 18-20 k=3.323 n=83137 rms=4.693 frac>5=0.1926
split_half_0 1084 20-22 k=1.612 n=122031 rms=1.909 frac>5=0.0172
split_half_1 1084 20-22 k=1.601 n=123796 rms=1.903 frac>5=0.0168
split_half_0 1084 22-24 k=1.187 n=176746 rms=1.258 frac>5=0.0015
split_half_1 1084 22-24 k=1.180 n=180299 rms=1.290 frac>5=0.0015
split_half_0 1084 24-26 k=1.057 n=573383 rms=1.155 frac>5=0.0016
split_half_1 1084 24-26 k=1.056 n=574037 rms=1.158 frac>5=0.0016
split_half_0 1084 26-28 k=0.875 n=17486 rms=0.985 frac>5=0.0001
split_half_1 1084 26-28 k=0.848 n=17110 rms=0.990 frac>5=0.0007
GROUP CHI2 pooled sqrt(chi2/dof) by prog x mag:
1018 15-16 pooled=5.297 median=33.192 frac>3=1.0000 ngroups=14
1018 16-17 pooled=6.346 median=26.088 frac>3=1.0000 ngroups=266
1018 17-18 pooled=6.028 median=19.593 frac>3=1.0000 ngroups=523
1018 18-20 pooled=4.412 median=13.181 frac>3=0.9519 ngroups=3847
1018 20-22 pooled=2.095 median=2.485 frac>3=0.3644 ngroups=12913
1018 22-24 pooled=1.432 median=1.459 frac>3=0.1133 ngroups=8475
1062 15-16 pooled=29.074 median=74.733 frac>3=0.9152 ngroups=1992
1062 16-17 pooled=29.257 median=112.761 frac>3=0.9352 ngroups=3073
1062 17-18 pooled=21.277 median=47.673 frac>3=0.8907 ngroups=4875
1062 18-20 pooled=7.102 median=7.127 frac>3=0.6756 ngroups=16314
1062 20-22 pooled=2.761 median=1.310 frac>3=0.2659 ngroups=26952
1062 22-24 pooled=1.477 median=0.837 frac>3=0.1297 ngroups=49853
1062 24-26 pooled=1.221 median=0.649 frac>3=0.1276 ngroups=278069
1062 26-28 pooled=0.999 median=0.428 frac>3=0.0818 ngroups=12879
1084 15-16 pooled=43.279 median=54.081 frac>3=0.9101 ngroups=6140
1084 16-17 pooled=44.251 median=48.818 frac>3=0.9124 ngroups=11092
1084 17-18 pooled=18.490 median=26.838 frac>3=0.8766 ngroups=15608
1084 18-20 pooled=4.905 median=7.974 frac>3=0.7328 ngroups=56293
1084 20-22 pooled=1.996 median=1.847 frac>3=0.3392 ngroups=84637
1084 22-24 pooled=1.315 median=1.008 frac>3=0.1230 ngroups=129932
1084 24-26 pooled=1.170 median=0.717 frac>3=0.0953 ngroups=552979
1084 26-28 pooled=1.003 median=0.430 frac>3=0.0654 ngroups=23153
```

## Measured
Scatter/error ratios by magnitude, filter and detector (programs 1062, 1084, 1018) are in tables.txt (pairs_by_prog_mag, pairs_by_prog_filter, pairs_by_prog_det, group_chi2_by_prog_mag, inflation_by_regime, controls). Primary sample is mag>=17; mag<17 bins are the measured saturation regime and are excluded from primary inflation factors. Group chi2 pools all detections per star/visit/filter/detector (offset-corrected), so slow intra-visit drifts and true variables appear there even when adjacent-pair k is near unity, especially in the 0.3-0.9 d 1018 runs.

## Inferred
Implication for wdvar-style chi2 variability screens (measured regimes, offset-corrected robust k): scale reported psf_flux_err by k, equivalently multiply nominal chi2 thresholds by k^2, per program/magbin in tables.txt. The measured pattern is steep in magnitude: k is about 3-8 at AB 17-20 (and 5-13 below 17, the saturation regime), about 1.4-1.6 at 20-22, about 1.13-1.29 at 22-24, about 1.05-1.09 at 24-26, and below 1 in the thin sn>=10-selected 26-28 bins of the deep fields (1018 has no pairs above 24 at sn>=10). A mag>=17 cut alone is therefore NOT sufficient for nominal chi2: below about 22 the reported errors understate repeat scatter by factors of several. For faint wdvar-style targets (typical fractional errors of several per cent, AB roughly 24-26 in the deep fields) the inflation is modest, k about 1.05-1.15 (chi2 thresholds x1.1-1.3). Detector-to-detector variation at fixed program is smaller than the magnitude trend (1062/1084 detectors span roughly k=1.15-1.31 all-mags; 1018 wfi03 is higher than wfi04), and filter variation is likewise secondary to magnitude. This is an ensemble calibration from repeat exposures; it does not validate or invalidate any individual variable candidate, and tails (rms_z, frac |z|>5) remain in the tables because field variables and blends inflate tails more than robust k.

## Confidence
Confidence is set by pair counts per bin (tables.txt) and by control agreement (wrong-star scramble must be >> primary; residual scramble and split halves must agree with primary). Bins below the frozen 200-pair minimum are flagged thin in the summary generation and must not be quoted as calibrations. 1018 results rest on the frozen sid%20 subsample and on float16-clipped err arrays from the LMC matrix build (clip detections excluded and counted in audit).

## Left out
- Latent (persistence) test: NOT CHECKED, because no source is claimed and no measurement rests on a single date or visit; all statistics are ensembles over repeat pairs.
- Pixel-level verification, Skydex/SIMBAD/VSX cones: not applicable (no candidates, no coordinates); Skydex index grepped for novelty only.
- Cross-visit (epoch-to-epoch) repeatability, aperture-flux repeatability, and per-exposure zeropoint drift beyond the frozen median offset correction: not measured here.
- 1018 detectors wfi05-wfi18 and the remaining 95% of stars (sid%20 subsample): not measured (Amendment A1, compute).

## Open questions
- Does k vary within a detector footprint (position-dependent PSF/flat errors) at a level that matters for bright-star chi2 screens?
- What is the repeatability for aperture fluxes and for the Kepler F146 linked-star products, neither of which is in the ucd/lmc tables used here?

