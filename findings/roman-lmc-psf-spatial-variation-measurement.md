---
id: roman-lmc-psf-spatial-variation-measurement
name: "Roman PSF spatial variation in the LMC (programs 1018 and 1006): per-detector FWHM and ellipticity maps, with 1018 epoch stability"
batch_count: 180
short_description: "Per-detector PSF variation maps for LMC programs 1018 (two epochs) and 1006"
claim: "Measurement, not a candidate list. Per-detector spatial maps of the Roman WFI PSF from Level-4 catalogue shapes (fwhm, semimajor, detector-frame ellipticity vector) for bright isolated stars (AB 17.5-21.0, S/N>50, neighbour beyond 1 arcsec) in the LMC programs 1018 and 1006: 4996646 primary rows from 72 frozen-selected exposures (1018 F146: 12 evenly spaced exposures in each of two epochs, 2026-11-17 and 2026-11-29/30, 12 d apart at rolls about 153.5 and 166 deg; 1006: 3 evenly spaced exposures per filter-segment for 8 filters x 2 segments = 48 exposures), 18 detectors per group. On the frozen 4x4 (1024 px) grid the median relative FWHM variation amplitude across detectors is 0.0079 observed (0.0068 noise-debiased diagnostic) and the detector-frame ellipticity-vector variation is 0.0077 observed (0.0072 diagnostic), with per-group values and position-scramble comparisons in the Measured section; the scramble comparison is the binding test where it disagrees with the analytic noise floor. For 1018 the deviation maps are built separately per epoch and correlated between epochs (C5), beside within-epoch exposure split-half replication (C1); for 1006 the two exp-id segments are likewise compared (C6). A planted smooth field is recovered through the same binning pipeline. 0 bins pass the frozen outlier gate, so no outlier table is staged. This is the LMC spatial counterpart to the deep-field PSF spatial measurement (PR1368), which used 1018 only as a 4-exposure pooled testbed with no epoch split; the other psfspatial entries cover other programs (1061 PR1385, 1007 PR1387, 1043 PR1388, bulge PR1389, ecliptic PR1390, 1026 PR1381, Kepler PR1377, M13 PR1376); no source is claimed."
claim_type: measurement
status: candidate
kind: psf-spatial-variation-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-lmc-psf-spatial-variation-measurement/fig_maps.png
    label: "Example per-detector variation maps (LMC programs 1018 and 1006). Left: relative FWHM deviation df from the detector median. Right: detector-frame ellipticity-vector deviation magnitude |de|. Rows are 1018 F146 epoch E1, 1018 F146 epoch E2, 1006 F146 and 1006 F213 at 4x4 bins; display detector is the largest-A_fwhm_sig detector in each group (a display choice, not a detection claim). The adjacent E1/E2 rows are the visual epoch comparison."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-psf-spatial-variation-measurement/fig_amplitudes.png
  figure_caption: "Observed per-detector variation amplitudes (4x4 bins) against the analytic noise-only floor (Monte Carlo, 2000 draws), LMC programs 1018 (F146E1/F146E2) and 1006 (8 filters). Left: relative FWHM amplitude. Right: detector-frame ellipticity-vector amplitude. Colours are filters/groups; X marks are group medians. Detector-groups below the frozen bin-count threshold are absent by design."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018 (LMC stare, F146) two epochs 2026-11-17 and 2026-11-29/30, and program 1006 (LMC, 8 imaging filters); 72 frozen-selected exposures
- Distinct from PR922 roman-commissioning-psf-shape-census-ellipticity (per-star ellipticity census and per-detector locus; no FWHM maps, no smoothness scale, no spatial replication controls)
- Distinct from PR1368 deep-field PSF spatial measurement (1049/1062, with 1018 as a 4-exposure pooled testbed and no epoch split); this entry adds the 1018 epoch-to-epoch comparison and program 1006
- Distinct from the PSF spatial variation measurements on other programs (1061 PR1385, 1007 PR1387, 1043 PR1388, bulge 1054 PR1389, ecliptic 1020/1083 PR1390, 1026 PR1381, Kepler 1087 PR1377, M13 1055 PR1376); this entry is 1018+1006 only
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006 (LMC fields), public products via STScI MAST; Level-4 catalogue products read through the public bucket (range reads, slimmed locally)"
reproduce:
  command: "sh findings/code/roman-lmc-psf-spatial-variation-measurement/run_all.sh"
  files:
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, inventory and frozen selection, slim build, measurement, figures, entry build)"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/01_inventory.py
    label: "Public-bucket L4 catalogue inventory for 1018+1006, frozen evenly-spaced selection, wcs metadata for selected exposures only"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/02_build_slim.py
    label: "HTTP-range slim build of the frozen columns for the selected exposures (AB 17.0-21.5 keep)"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/03_measure.py
    label: "Frozen spatial measurement: bin maps, amplitudes with noise Monte Carlo, variograms, controls C1-C6 (incl. 1018 epoch and 1006 segment comparisons), outlier gate"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/04_figures.py
    label: "Amplitude-vs-noise figure and example detector variation maps (1018 E1/E2 adjacent rows)"
  - path: findings/code/roman-lmc-psf-spatial-variation-measurement/05_summary.py
    label: "Tables bundle and this entry, numbers read from the measured tables"
  - path: findings/assets/roman-lmc-psf-spatial-variation-measurement/fig_amplitudes.png
    label: "Observed amplitudes vs analytic noise floor, per detector"
  - path: findings/assets/roman-lmc-psf-spatial-variation-measurement/fig_maps.png
    label: "Example per-detector FWHM and ellipticity variation maps, incl. 1018 epochs E1/E2"
  - path: findings/assets/roman-lmc-psf-spatial-variation-measurement/tables_bundle.txt
    label: "Inventory, selected wcs metadata, slim log, load log, summary numbers, amplitudes, structure scales, variograms, controls, epoch/segment comparisons, detector reference, frozen rules"
  data_inputs: "Public Level-4 direct catalogue products (excluding _p_ pixel tables) for programs 1018 (F146) and 1006 (F062 F087 F106 F129 F146 F158 F184 F213), frozen-selected exposures only, read through the anonymous public bucket by HTTP range (frozen slim columns only); wfi01 _wcs headers for selected exposures for dates/pointings. Frozen rules dated 2026-12-14 in the bundle, written before any LMC shape statistic for this task was computed; estimators copied unchanged from the deep-field PSF spatial measurement."
summary_rows:
- label: "Sample"
  value: "4996646 primary rows; 72 selected exposures (1018 F146 12 per epoch x2; 1006 48 = 8 filters x 2 segments x 3), 18 detectors per group; selected dates: 1006 F062 2026-11-09 to 2026-11-10; 1006 F087 2026-11-09 to 2026-11-10; 1006 F106 2026-11-09 to 2026-11-10; 1006 F129 2026-11-09 to 2026-11-10; 1006 F146 2026-11-09 to 2026-11-10; 1006 F158 2026-11-09 to 2026-11-10; 1006 F184 2026-11-09 to 2026-11-10; 1006 F213 2026-11-09 to 2026-11-10; 1018 F146E1 2026-11-17; 1018 F146E2 2026-11-29 to 2026-11-30"
  dim: "AB 17.5-21.0, S/N>50, neighbour >1 arcsec, not extended, 20 px edge margin; no flag cuts (flag-bit fractions in summary_numbers.txt)"
- label: "Variation amplitudes (4x4, all groups pooled median)"
  value: "A_fwhm 0.0079 obs, 0.0068 signal diagnostic; A_e 0.0077 obs, 0.0072 signal"
  dim: "Per-group medians, noise floors and scramble levels are in the Measured section and bundle"
- label: "1018 epoch stability (C5 vs C1)"
  value: "C5 epoch mapcorr median r_df 0.48, r_de 0.87 (n=18); within-epoch C1 r_df 0.98, r_de 0.97; reference medians: |rel fwhm diff| 0.0100, e_det diff 0.0017"
  dim: "Each epoch map is vs its own detector reference; scramble (C3) is run per epoch group"
- label: "Controls"
  value: "split-half by exposure and bright/faint correlations per group in Measured; 1006 segment C6 median r_df 0.32, r_de 0.87; planted slopes: 1006 F062 df slope 0.94, de1 0.90, de2 0.90; 1006 F087 df slope 0.95, de1 0.90, de2 0.90; 1006 F106 df slope 0.94, de1 0.91, de2 0.91; 1006 F129 df slope 0.97, de1 0.88, de2 0.91; 1006 F146 df slope 0.97, de1 0.91, de2 0.92; 1006 F158 df slope 0.95, de1 0.90, de2 0.92; 1006 F184 df slope 0.91, de1 0.81, de2 0.91; 1006 F213 df slope 0.94, de1 0.81, de2 0.91; 1018 F146E1 df slope 0.89, de1 0.91, de2 0.90; 1018 F146E2 df slope 0.81, de1 0.90, de2 0.91"
  dim: "Position scramble (x10) is the binding spatial test; planted field goes through the whole binning pipeline"
- label: "Outlier bins"
  value: "0 bins pass the frozen outlier gate; no outlier table staged"
  dim: "Gate combines 5-sigma (analytic) deviations, exposure split-half agreement and bright/faint sign agreement, plus 1018 epoch df-sign agreement"
---

# Roman PSF spatial variation in the LMC (programs 1018 and 1006)

Measurement only. No candidate is claimed. Two LMC programs are measured
with the frozen estimators of the deep-field PSF spatial measurement:
program 1018 (F146 stare; two epochs 12 d apart) and program 1006 (eight
imaging filters in two exp-id segments). For 1018 the headline question is
epoch stability: deviation maps are built separately for epoch E1
(2026-11-17, roll about 153.5 deg) and E2 (2026-11-29/30, roll about
166 deg), in DETECTOR coordinates, and correlated detector by detector
against the within-epoch exposure split-half replication. The deep-field
entry (PR1368) used 1018 only as a 4-exposure pooled testbed with no epoch
split; this entry is the systematic 1018 epoch comparison plus the first
1006 PSF spatial measurement. Only 72 of the 1609 direct exposures in the
two programs are used, by the frozen evenly-spaced selection in the rules
(bundle): this is a sampled measurement with quantified replication, not
a full-census claim.

## What was measured, and on what

Frozen rules were written on 2026-12-14 before any LMC shape statistic
for this task was computed (bundle). The primary star sample is identical
to the sibling psfspatial entries for comparability: AB 17.5-21.0 from
psf_flux, S/N>50, nearest neighbour beyond 1 arcsec, not extended, at
least 20 pixels from a detector edge; no catalogue flag is a cut
(flag-bit fractions for primary rows are in summary_numbers.txt in the
bundle). Inputs are the direct Level-4 catalogues (pixel-table _p_ keys
excluded) for the selected exposures, read by HTTP range and slimmed to
the frozen columns keeping AB 17.0-21.5 rows (inventory, selected-exposure
wcs metadata and slim logs in the bundle). Selected exposures: 1018 F146,
12 evenly spaced per epoch (E1 segment r0101801003, E2 segment
r0101802001; the singleton r0101801004 exposure at a different target is
excluded by the frozen rule); 1006, 3 evenly spaced exposures per
(filter, segment) for F062, F087, F106, F129, F146, F158, F184, F213 in
both exp-id segments. Primary rows: 4996646. Selected-exposure dates
(from wcs headers): 1006 F062 2026-11-09 to 2026-11-10; 1006 F087 2026-11-09 to 2026-11-10; 1006 F106 2026-11-09 to 2026-11-10; 1006 F129 2026-11-09 to 2026-11-10; 1006 F146 2026-11-09 to 2026-11-10; 1006 F158 2026-11-09 to 2026-11-10; 1006 F184 2026-11-09 to 2026-11-10; 1006 F213 2026-11-09 to 2026-11-10; 1018 F146E1 2026-11-17; 1018 F146E2 2026-11-29 to 2026-11-30.

Per (program, group, detector) a reference is formed from the pooled
primary rows of that group (median fwhm, semimajor, detector-frame
ellipticity median vector; for 1018 the references are per epoch). Maps
are per-bin deviations from that reference on frozen grids: primary 4x4
(1024 px bins), secondary 2x2 and 8x8 (512 px). The headline variation
amplitudes are n-weighted rms map deviations over bins with n>=20:
A_fwhm for relative FWHM deviation df=(fwhm_bin-fwhm_det)/fwhm_det, and A_e
for the detector-frame ellipticity deviation vector de. Noise floors come
from a 2000-draw Monte Carlo of bin medians using analytic MAD-based bin
sigmas; headline amplitudes are not noise-subtracted, and a labelled
diagnostic signal amplitude sqrt(max(A_obs^2-A_noise^2,0)) is reported
beside them. Smoothness uses the semivariogram of each map within a
detector (pooled over detectors of a group), with the structure scale
defined as the lag where rho(h)=1-gamma(h)/gamma(largest) first falls
below 0.5.

## Measured

- **1006 F062** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0081 (noise 0.0054, signal diagnostic 0.0060, position-scramble median 0.0052); A_e median 0.0091 (noise 0.0036, signal diagnostic 0.0084, scramble median 0.0030); df range median 0.0304.
- **1006 F087** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0090 (noise 0.0050, signal diagnostic 0.0076, position-scramble median 0.0053); A_e median 0.0105 (noise 0.0033, signal diagnostic 0.0099, scramble median 0.0027); df range median 0.0350.
- **1006 F106** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0081 (noise 0.0045, signal diagnostic 0.0067, position-scramble median 0.0051); A_e median 0.0078 (noise 0.0028, signal diagnostic 0.0072, scramble median 0.0022); df range median 0.0318.
- **1006 F129** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0072 (noise 0.0039, signal diagnostic 0.0061, position-scramble median 0.0043); A_e median 0.0082 (noise 0.0026, signal diagnostic 0.0078, scramble median 0.0020); df range median 0.0278.
- **1006 F146** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0083 (noise 0.0040, signal diagnostic 0.0073, position-scramble median 0.0044); A_e median 0.0077 (noise 0.0024, signal diagnostic 0.0073, scramble median 0.0019); df range median 0.0308.
- **1006 F158** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0057 (noise 0.0032, signal diagnostic 0.0048, position-scramble median 0.0030); A_e median 0.0065 (noise 0.0023, signal diagnostic 0.0061, scramble median 0.0018); df range median 0.0221.
- **1006 F184** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0052 (noise 0.0027, signal diagnostic 0.0043, position-scramble median 0.0023); A_e median 0.0070 (noise 0.0020, signal diagnostic 0.0067, scramble median 0.0017); df range median 0.0195.
- **1006 F213** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0052 (noise 0.0025, signal diagnostic 0.0044, position-scramble median 0.0021); A_e median 0.0061 (noise 0.0021, signal diagnostic 0.0058, scramble median 0.0017); df range median 0.0182.
- **1018 F146E1** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0138 (noise 0.0027, signal diagnostic 0.0135, position-scramble median 0.0030); A_e median 0.0079 (noise 0.0017, signal diagnostic 0.0076, scramble median 0.0013); df range median 0.0512.
- **1018 F146E2** (18 of 18 detectors reach >=4 bins with n>=20): A_fwhm median 0.0143 (noise 0.0028, signal diagnostic 0.0141, position-scramble median 0.0029); A_e median 0.0081 (noise 0.0017, signal diagnostic 0.0078, scramble median 0.0013); df range median 0.0547.

- **Position scramble vs real (C3, x10; binding test).** 1006 F062 FWHM real/scramble 1.57x, ellipticity real/scramble 3.07x; 1006 F087 FWHM real/scramble 1.70x, ellipticity real/scramble 3.97x; 1006 F106 FWHM real/scramble 1.61x, ellipticity real/scramble 3.51x; 1006 F129 FWHM real/scramble 1.67x, ellipticity real/scramble 4.04x; 1006 F146 FWHM real/scramble 1.90x, ellipticity real/scramble 4.09x; 1006 F158 FWHM real/scramble 1.94x, ellipticity real/scramble 3.68x; 1006 F184 FWHM real/scramble 2.28x, ellipticity real/scramble 4.22x; 1006 F213 FWHM real/scramble 2.51x, ellipticity real/scramble 3.58x; 1018 F146E1 FWHM real/scramble 4.58x, ellipticity real/scramble 6.25x; 1018 F146E2 FWHM real/scramble 5.02x, ellipticity real/scramble 6.31x.
  Where a real median amplitude is at its scramble level, no spatial
  detection is claimed for that group/quantity regardless of the analytic
  noise diagnostic; where it is well above scramble, the spatial pattern
  is position-tied rather than a sampling artefact. Per-group scramble
  medians and spreads are in controls_pooled.csv in the bundle. For 1018
  the scramble is run separately per epoch group, so each epoch map must
  separately beat its own scramble before any epoch comparison is read.
- **Structure scales.** 1006 F062 df: <=512 (grid 8, 18 qualifying detectors); 1006 F062 de: 2349 (grid 8, 18 qualifying detectors); 1006 F087 df: 749 (grid 8, 18 qualifying detectors); 1006 F087 de: 2421 (grid 8, 18 qualifying detectors); 1006 F106 df: <=512 (grid 8, 18 qualifying detectors); 1006 F106 de: 2366 (grid 8, 18 qualifying detectors); 1006 F129 df: 838 (grid 8, 18 qualifying detectors); 1006 F129 de: 2407 (grid 8, 18 qualifying detectors); 1006 F146 df: 756 (grid 8, 18 qualifying detectors); 1006 F146 de: 2482 (grid 8, 18 qualifying detectors); 1006 F158 df: <=512 (grid 8, 18 qualifying detectors); 1006 F158 de: 2398 (grid 8, 18 qualifying detectors); 1006 F184 df: 1522 (grid 8, 18 qualifying detectors); 1006 F184 de: 2504 (grid 8, 18 qualifying detectors); 1006 F213 df: 1676 (grid 8, 18 qualifying detectors); 1006 F213 de: 2507 (grid 8, 18 qualifying detectors); 1018 F146E1 df: <=512 (grid 8, 18 qualifying detectors); 1018 F146E1 de: 2195 (grid 8, 18 qualifying detectors); 1018 F146E2 df: <=512 (grid 8, 18 qualifying detectors); 1018 F146E2 de: 2134 (grid 8, 18 qualifying detectors).
  NOT_MEASURED means fewer than 9 detectors reached 16 usable bins at the
  frozen rule; no coarser grid was substituted after seeing the counts.
- **Split-half by exposure (C1).** Median correlations between odd/even
  exposure-half maps, per group (df / de): 1006 F062: r_df=0.31, r_de=0.78 (n=18); 1006 F087: r_df=0.37, r_de=0.87 (n=18); 1006 F106: r_df=0.31, r_de=0.80 (n=18); 1006 F129: r_df=0.41, r_de=0.86 (n=18); 1006 F146: r_df=0.35, r_de=0.84 (n=18); 1006 F158: r_df=0.37, r_de=0.85 (n=18); 1006 F184: r_df=0.50, r_de=0.91 (n=18); 1006 F213: r_df=0.68, r_de=0.88 (n=18); 1018 F146E1: r_df=0.98, r_de=0.97 (n=18); 1018 F146E2: r_df=0.99, r_de=0.97 (n=18). This is the
  within-group replication baseline: odd/even halves of the same selected
  exposures.
- **Bright/faint split (C2).** Per group (df / de): 1006 F062: r_df=0.47, r_de=0.65 (n=18); 1006 F087: r_df=0.60, r_de=0.64 (n=18); 1006 F106: r_df=0.69, r_de=0.66 (n=18); 1006 F129: r_df=0.62, r_de=0.74 (n=18); 1006 F146: r_df=0.63, r_de=0.79 (n=18); 1006 F158: r_df=0.62, r_de=0.63 (n=18); 1006 F184: r_df=0.60, r_de=0.69 (n=18); 1006 F213: r_df=0.64, r_de=0.68 (n=18); 1018 F146E1: r_df=0.74, r_de=0.61 (n=18); 1018 F146E2: r_df=0.63, r_de=0.62 (n=18). Pooled
  over all detector-groups the bright/faint medians are r_df 0.61,
  r_de 0.67 (median |df| bright/faint difference
  0.150, against 0.010 for the exposure
  split-half; |de| difference 0.008 against
  0.003). Whether the maps transfer across magnitude
  mixes is read from these numbers per group; no magnitude-independent
  correction is claimed beyond what C2 shows.
- **1018 epoch stability (C5).** Between-epoch map correlations (E1 vs E2,
  each epoch vs its own detector reference, bins n>=10 in both): median
  r_df 0.48, r_de 0.87 over 18 detectors
  (median |E1-E2| differences: df 0.0096, de 0.0037).
  The within-epoch exposure split-half baseline for 1018 is r_df
  0.98, r_de 0.97: the epoch comparison is to be
  read against that baseline (at the C1 level the deviation patterns
  replicate across the 12 d epoch gap and the ~12 deg roll change in
  detector coordinates; well below it, the maps are epoch-specific).
  Detector reference levels between epochs: median relative fwhm
  difference 0.0100 (median absolute
  0.0100), semimajor relative difference
  0.0104 (median absolute
  0.0104), ellipticity-vector difference
  0.0017, over 18 detectors (per-detector table
  in epoch_compare.csv in the bundle).
- **1006 segment reproducibility (C6).** Segment-1 vs segment-2 map
  correlations per filter (df / de): F062: r_df=0.28, r_de=0.84 (n=18); F087: r_df=0.37, r_de=0.89 (n=18); F106: r_df=0.20, r_de=0.87 (n=18); F129: r_df=0.26, r_de=0.87 (n=18); F146: r_df=0.25, r_de=0.89 (n=18); F158: r_df=0.32, r_de=0.86 (n=18); F184: r_df=0.49, r_de=0.89 (n=18); F213: r_df=0.56, r_de=0.86 (n=18); pooled median r_df
  0.32, r_de 0.87. Reference differences between
  segments: median absolute relative fwhm difference
  0.0126, ellipticity-vector difference
  0.0017.
- **Planted field (C4).** A known field (3% sinusoidal relative FWHM
  pattern; 0.02 ellipticity vector pattern) injected before binning is
  recovered, per group, as: 1006 F062 df slope 0.94, de1 0.90, de2 0.90; 1006 F087 df slope 0.95, de1 0.90, de2 0.90; 1006 F106 df slope 0.94, de1 0.91, de2 0.91; 1006 F129 df slope 0.97, de1 0.88, de2 0.91; 1006 F146 df slope 0.97, de1 0.91, de2 0.92; 1006 F158 df slope 0.95, de1 0.90, de2 0.92; 1006 F184 df slope 0.91, de1 0.81, de2 0.91; 1006 F213 df slope 0.94, de1 0.81, de2 0.91; 1018 F146E1 df slope 0.89, de1 0.91, de2 0.90; 1018 F146E2 df slope 0.81, de1 0.90, de2 0.91. Slopes near 1 with small
  rms mean the binning pipeline does not materially attenuate smooth
  planted fields; slopes far from 1 bound, rather than validate, the maps
  for that group.
- **Outlier bins.** 0 4x4 bins pass the frozen gate (5-sigma
  analytic deviation in both df and de, exposure-half sign/vector agreement,
  bright/faint df sign agreement, and for 1018 epoch df-sign agreement). No outlier table is staged; the full bin tables are rebuilt by run_all.sh from the public products.

## Inferred

Within a detector, the PSF shape deviates from its detector median by the
amplitudes above (per group, in the Measured section). Analyses that model
the PSF per detector for these LMC programs should therefore budget a
position-dependent term of the measured size (or fit it per detector from
the same catalogue shapes, at matched magnitude mix where C2 requires it),
rather than assuming one PSF number per detector. For 1018, whether a
single pooled-epoch correction is defensible is exactly the C5-vs-C1
comparison above; the per-epoch amplitudes and reference levels are
tabled separately so either choice can be costed. For 1006 the pooled
maps are the product, with C6 bounding segment-to-segment transfer.

## Confidence and limits

Confidence rests on the controls reported beside each number: exposure
split-half replication (C1), position-scramble collapse (the binding
test, C3, per epoch for 1018), planted-field recovery through the whole
pipeline (C4), and the epoch/segment comparisons (C5/C6). Catalogue shape
columns only (no pixel re-measurement); bright isolated sample only;
72 selected exposures of 1609 direct exposures in the two programs by the
frozen evenly-spaced rule; 1018 epochs differ in roll by about 12 deg and
are 12 d apart (detector-frame comparison); 1006 mosaic pointings pooled
in detector coordinates; GRISM and _p_ pixel tables excluded;
detector-frame ellipticity is the headline observable (sky-frame medians
are in the rebuilt bin tables); no latent-image test applies because no
source is claimed; known-object checks are not applicable.
