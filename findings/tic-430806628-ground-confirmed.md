---
id: tic-430806628-ground-confirmed
name: TIC 430806628 (TYC 3982-17-1)
short_description: "A-type star near V345 Lac with a ground-confirmed eclipse every 1.87 days"
claim: "TIC 430806628 (TYC 3982-17-1, V = 10.32) shows a minimum every 1.869478 ± 0.000002 d in TESS QLP photometry. Ground-based photometry from Setúbal, Portugal, on 2026 December 5–6, through an aperture of at most 8.9 arcsec radius, recorded an 8.19 ± 0.31% eclipse centered 4.2 min earlier than the 72-minimum TESS ephemeris predicts, favoring an eclipsing source close to TIC 430806628."
claim_type: new discovery
kind: eclipsing-binary
uat:
  - Eclipsing binary stars
  - Light curves
moving: false
discoverer: "Sean League, Alexandre Santana"
discovered_date: "2026-10-15"
viewer: data-plot
images:
  cutout: findings/assets/tic-430806628-ground-confirmed/finder_close.webp
  cutout_label: "Close finder chart, 8 × 8 arcmin, DSS2 red (N up, E left); TIC 430806628 marked in red"
  fov_arcsec: 480
  survey: auto
  blink_surveys:
    - dss2
    - ps1
  scale_label: "1 arcmin bar"
  figure: findings/assets/tic-430806628-ground-confirmed/ground_lightcurve.webp
  figure_caption: "Ground-based light curve of TIC 430806628 from Setúbal on 2026 December 5–6, divided by the fitted linear baseline, with residuals; the eclipse is 8.19% deep."
coords:
  ra_deg: 333.885918
  dec_deg: 53.688700
  epoch_mjd: null
identifiers:
  - TIC 430806628
  - TYC 3982-17-1
  - TYC 3982-00017-1
  - Gaia DR3 2004587272882947072
  - 2MASS J22153260+5341194
summary_rows:
  - label: TESS ephemeris
    value: "P = 1.869478 d"
    dim: "±0.000002 d; Min = BTJD 2862.3671 + 1.869478 E; 72 minima, rms 6.8 min"
  - label: TESS sectors
    value: "16, 17, 56, 57, 83, 84"
    dim: "QLP version 1; sectors 76 and 77 not used for minima"
  - label: TESS depth
    value: "5.1% (0.949 of median)"
    dim: "outer width about 2.3 h"
  - label: Possible secondary
    value: "0.83% near phase 0.538"
    dim: "needs confirmation"
  - label: Ground minimum
    value: "BJD(TDB) 2461380.3803"
    dim: "±0.0013; 2026-12-05 21:04:36 UTC; O−C −4.2 min"
  - label: Ground depth
    value: "8.19%"
    dim: "±0.31%; FWHM 114.8 ± 5.0 min; aperture radius 6.0–8.9 arcsec"
viewer_data:
  plot:
    mode: timeseries
    title: "Ground-based light curve, Setúbal, 2026 December 5–6"
    x_label: "Minutes from cycle-812 prediction (BJD(TDB) 2461380.383236)"
    y_label: "Relative flux change from series median (%)"
    series:
      - label: "TIC 430806628 (ground, 30 s)"
        color: '#163f62'
        style: points
        points:
        - [-130.62, 2.436, 0.717]
        - [-129.11, -0.085, 0.701]
        - [-127.6, 3.737, 0.719]
        - [-126.09, 1.643, 0.711]
        - [-124.59, -1.035, 0.699]
        - [-123.08, 3.084, 0.727]
        - [-121.57, -0.232, 0.708]
        - [-120.06, 3.733, 0.736]
        - [-118.55, 4.383, 0.727]
        - [-117.04, 5.896, 0.738]
        - [-115.53, 3.007, 0.713]
        - [-114.03, 0.422, 0.721]
        - [-112.52, 1.786, 0.71]
        - [-111.01, 2.476, 0.732]
        - [-109.5, 4.112, 0.724]
        - [-107.99, 3.059, 0.72]
        - [-106.49, 5.413, 0.738]
        - [-104.98, 1.095, 0.72]
        - [-103.47, 1.989, 0.724]
        - [-101.96, 1.897, 0.71]
        - [-100.45, 1.021, 0.71]
        - [-98.94, 3.468, 0.718]
        - [-97.43, -0.324, 0.71]
        - [-95.92, 5.218, 0.748]
        - [-94.41, 2.304, 0.722]
        - [-92.9, 3.175, 0.725]
        - [-91.39, 1.993, 0.715]
        - [-89.88, 2.189, 0.729]
        - [-88.37, 0.911, 0.736]
        - [-86.86, 2.202, 0.74]
        - [-85.35, -0.348, 0.705]
        - [-83.84, -0.529, 0.702]
        - [-82.33, 2.134, 0.737]
        - [-80.82, 2.28, 0.745]
        - [-79.31, 1.474, 0.736]
        - [-77.8, 0.055, 0.734]
        - [-76.29, -1.763, 0.705]
        - [-74.77, 0.946, 0.753]
        - [-73.26, 3.061, 0.74]
        - [-71.75, 1.897, 0.751]
        - [-70.24, 0.0, 0.734]
        - [-68.73, -1.048, 0.715]
        - [-67.22, -1.454, 0.733]
        - [-65.71, -0.117, 0.751]
        - [-64.2, 2.877, 0.753]
        - [-62.7, -0.286, 0.743]
        - [-61.19, -3.515, 0.716]
        - [-59.67, -3.384, 0.713]
        - [-58.16, 0.925, 0.749]
        - [-56.65, -2.188, 0.745]
        - [-55.14, -1.258, 0.737]
        - [-53.63, -1.882, 0.741]
        - [-52.12, -5.881, 0.713]
        - [-50.61, -8.331, 0.72]
        - [-49.1, -3.718, 0.737]
        - [-47.59, -3.914, 0.751]
        - [-46.08, -3.671, 0.756]
        - [-44.57, -4.315, 0.757]
        - [-43.06, -4.307, 0.745]
        - [-41.54, -3.365, 0.764]
        - [-40.03, -3.093, 0.746]
        - [-38.53, -5.024, 0.774]
        - [-37.01, -4.26, 0.747]
        - [-35.5, -4.037, 0.767]
        - [-33.99, -3.811, 0.76]
        - [-32.48, -5.929, 0.764]
        - [-30.97, -7.655, 0.742]
        - [-29.46, -3.277, 0.775]
        - [-27.95, -3.407, 0.784]
        - [-26.44, -4.63, 0.77]
        - [-24.93, -5.684, 0.771]
        - [-23.42, -4.612, 0.801]
        - [-21.91, -5.018, 0.786]
        - [-20.4, -3.955, 0.787]
        - [-18.89, -5.956, 0.774]
        - [-17.38, -5.508, 0.787]
        - [-15.86, -5.837, 0.766]
        - [-14.35, -5.717, 0.792]
        - [-12.84, -8.63, 0.762]
        - [-11.33, -5.328, 0.798]
        - [-9.82, -5.17, 0.776]
        - [-8.31, -4.527, 0.8]
        - [-6.8, -5.2, 0.792]
        - [-5.29, -6.103, 0.807]
        - [-3.78, -8.937, 0.759]
        - [-2.27, -6.673, 0.8]
        - [-0.76, -6.586, 0.797]
        - [0.75, -6.417, 0.824]
        - [2.26, -5.428, 0.815]
        - [3.77, -6.457, 0.815]
        - [5.28, -5.529, 0.832]
        - [6.79, -5.416, 0.837]
        - [8.3, -4.43, 0.838]
        - [9.81, -3.913, 0.855]
        - [11.32, -5.366, 0.844]
        - [12.83, -4.088, 0.857]
        - [14.34, -4.627, 0.855]
        - [15.85, -3.792, 0.856]
        - [17.36, -3.996, 0.853]
        - [18.87, -3.51, 0.873]
        - [20.38, -4.83, 0.84]
        - [21.89, -3.667, 0.854]
        - [23.4, -4.269, 0.829]
        - [24.92, -5.147, 0.86]
        - [26.43, -2.959, 0.896]
        - [27.94, -3.141, 0.945]
        - [29.45, -1.954, 0.896]
        - [30.96, -3.039, 0.893]
        - [32.47, -4.781, 0.874]
        - [33.98, -2.778, 0.9]
        - [35.49, -1.886, 0.925]
        - [37.0, -2.472, 0.888]
        - [38.51, -1.946, 0.887]
        - [40.02, -1.784, 0.902]
        - [41.53, -1.057, 0.897]
        - [43.04, -4.195, 0.877]
        - [44.55, -1.016, 0.89]
        - [46.06, -0.83, 0.912]
        - [47.57, 1.017, 0.909]
        - [49.08, -1.708, 0.916]
        - [50.59, -3.327, 0.875]
        - [52.1, -1.26, 0.911]
        - [53.61, -1.457, 0.89]
        - [55.12, -3.386, 0.901]
        - [56.63, 0.359, 0.932]
        - [58.14, -3.36, 0.92]
        - [59.65, -1.101, 0.911]
        - [61.16, -1.163, 0.924]
        - [62.67, -0.736, 0.921]
        - [64.18, -2.447, 0.947]
        - [65.69, -1.48, 0.927]
        - [67.2, 2.232, 0.964]
        - [68.71, 2.737, 0.932]
        - [70.22, 1.062, 0.959]
        - [71.73, -0.389, 0.94]
        - [73.24, -0.312, 0.968]
        - [74.75, -0.019, 0.949]
        - [76.26, -0.572, 0.973]
        - [77.78, -1.359, 0.955]
        - [79.29, 3.218, 0.993]
        - [80.8, -2.156, 0.945]
        - [82.31, 4.319, 0.995]
        - [83.82, 0.027, 0.97]
        - [85.33, 3.143, 1.013]
        - [86.84, -0.603, 0.978]
        - [88.34, -0.039, 0.99]
        - [89.86, 2.604, 1.002]
        - [91.37, 1.522, 1.031]
        - [92.87, 3.647, 1.022]
        - [94.38, 1.363, 1.038]
        - [95.9, 3.032, 0.995]
        - [97.41, 0.61, 1.046]
        - [98.92, 0.435, 1.042]
        - [100.43, 6.165, 1.104]
        - [101.94, 0.484, 1.047]
        - [103.45, 5.394, 1.091]
        - [104.96, -0.144, 1.062]
        - [106.47, 3.682, 1.118]
        - [107.98, 3.86, 1.097]
        - [109.49, 5.706, 1.144]
        - [111.0, 2.145, 1.143]
        - [112.51, 3.288, 1.127]
        - [114.02, 2.68, 1.1]
        - [115.52, 5.605, 1.147]
        - [117.04, 1.607, 1.103]
        - [118.54, 2.744, 1.15]
        - [120.06, 3.534, 1.119]
        - [121.57, 2.266, 1.168]
        - [123.08, 4.645, 1.138]
        - [124.59, 1.221, 1.175]
        - [126.1, 3.686, 1.174]
        - [127.61, 2.998, 1.192]
        - [129.12, 4.106, 1.191]
        - [130.63, 0.966, 1.227]
        - [132.14, 3.514, 1.207]
        - [133.65, 4.592, 1.28]
        - [135.16, 3.419, 1.243]
        - [136.67, 1.476, 1.269]
        - [138.18, 2.871, 1.276]
        - [139.69, 3.009, 1.369]
        - [141.2, 4.457, 1.272]
        - [142.7, 3.083, 1.329]
        - [144.21, 1.084, 1.265]
        - [145.72, 1.559, 1.343]
        - [147.23, 2.474, 1.274]
        - [148.74, 3.092, 1.353]
        - [150.25, 3.943, 1.324]
        - [151.76, 2.824, 1.391]
        - [153.27, 3.427, 1.357]
        - [154.78, 2.575, 1.383]
        - [156.29, 2.118, 1.336]
        - [157.81, 2.036, 1.353]
        - [159.31, 2.887, 1.347]
        - [160.82, 2.142, 1.401]
        - [162.33, 3.813, 1.367]
        - [163.85, 4.262, 1.437]
        - [165.35, 3.249, 1.38]
        - [166.86, 1.833, 1.44]
        - [168.38, 3.125, 1.381]
        - [169.89, 2.123, 1.485]
        - [171.4, 4.146, 1.409]
        - [172.91, 4.676, 1.495]
        - [174.42, 2.406, 1.418]
        - [175.93, 2.958, 1.54]
        - [177.44, 2.471, 1.449]
reproduce:
  command: null
  files:
    - path: findings/code/tic-430806628-ground-confirmed/TIC430806628_Measurements_AIJ.tsv
      label: "AstroImageJ ground-based measurement table (205 exposures)"
    - path: findings/code/tic-430806628-ground-confirmed/tess_minima_72.csv
      label: "The 72 TESS minimum timings used for the ephemeris"
  repo: null
  data_inputs: "TESS QLP light curves from MAST (sectors 16, 17, 56, 57, 83, 84); ground-based series by A. Santana, STB Astro Observatory (MPC R40)"
credit:
  observed_by: "NASA TESS (QLP); Alexandre Santana, STB Astro Observatory (MPC R40), Setúbal, Portugal (ground-based photometry, 200 mm f/5 Newtonian, IMX533, UV–IR-cut filter)"
  measured_by: "Sean League (TESS minima and ephemeris); Alexandre Santana (AstroImageJ ground-based photometry)"
  found_by: "Sean League (TESS signal, research note of 15 October 2026); ground-based photometry and timing by Sean League and Alexandre Santana"
data:
  survey: "TESS; ground-based photometry"
  release: "TESS Quick-Look Pipeline (QLP) light curves; Gaia DR3"
  usage_rules: "Public NASA MAST and ESA Gaia archive products; ground-based data from the authors."
known_check:
  date: "2026-12-24"
  sources:
    - "SIMBAD (IDIA mirror), by TIC ID and 60 arcsec cone: TYC 3982-17-1, object type Star; no variable or eclipsing-binary classification"
    - "AAVSO VSX (VizieR B/vsx mirror at CfA), 90 arcsec cone: 3 entries, all different stars (Gaia DR3 2004587375957649792 ROT at 52 arcsec; ASASSN-V J221540.91+534140.4 SR at 77 arcsec; ZTF J221542.35+534056.0 BY at 90 arcsec); none on TIC 430806628"
    - "ExoFOP-TESS: 0 TOIs, 0 CTOIs, 0 planet parameters, 0 files, 0 time-series observations"
    - "arXiv API, OpenAlex, Zenodo: 0 records matching TIC 430806628 or TYC 3982-17-1"
    - "Skydex llms.txt index, findings/*.md, and findings/_aliases.json: 0 matches by TIC ID, Gaia DR3 ID, or position (within 10 arcmin)"
    - "Sean's earlier checks (21 November 2026): not in the Villanova TESS EB catalogue; nearest catalogued EB 1376 arcsec away"
  result: "No catalog, literature, or Skydex entry describes TIC 430806628 as an eclipsing or variable star as of 2026-12-24."
reported_to: "submitted to RNAAS, manuscript AAS85192 (2026-12-14), pending; not submitted to VSX"
---

## Plain-language summary
TIC 430806628 is an A-type star in Lacerta that dims by several percent every 1.87 days. A small ground-based telescope in Portugal watched one of these fadings through a narrow aperture and recorded an 8 percent eclipse close to the predicted time, supporting that this star is an eclipsing binary.

## Introduction
Sean League found a minimum every 1.87 days on TIC 430806628 in public TESS QLP light curves of the field around V345 Lacertae (research note, 15 October 2026). Neighbors at 15 and 18 arcsec have no QLP light curves, and TESS centroid shifts do not identify the variable star, so the target was observed from the ground through a much smaller aperture.

## Methods
League timed 72 minima with parabola fits in QLP light curves from sectors 16, 17, 56, 57, 83, and 84 (quality-zero cadences). Alexandre Santana observed from STB Astro Observatory with a 200 mm f/5 Newtonian, an IMX533 detector, and a UV–IR-cut filter, taking 205 exposures of 30 s from 18:58 UTC on December 5 to 00:06 UTC on December 6. AstroImageJ apertures of 6.0–8.9 arcsec radius excluded the centers of both neighbors, and five comparison stars formed the ensemble.

## Results
The TESS ephemeris is Min = BTJD 2862.3671 + 1.869478 E, predicting cycle 812 at BJD(TDB) 2461380.383236. The ground eclipse center is BJD(TDB) 2461380.3803 ± 0.0013, O−C −4.2 min, within the 6.8 min TESS scatter. The depth is 8.19 ± 0.31% and the full width at half depth is 114.8 ± 5.0 min. The binned TESS fold also shows a possible secondary eclipse about 0.83% deep near phase 0.538.

![Ground-based light curve of TIC 430806628 from Setúbal](assets/tic-430806628-ground-confirmed/ground_lightcurve.webp)

## Discussion
Model and window tests show the true ground timing uncertainty is several minutes. Gaia DR3 gives RUWE 6.30 and multiple image peaks in 66% of windows, so an unresolved companion remains possible. A doubled period near 3.74 d is possible but less likely, because the two halves of the 3.74-day fold are indistinguishable. Confirming the shallow secondary eclipse and obtaining radial velocities would settle the orbital period and the nature of the companion.
