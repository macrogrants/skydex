---
id: tic-415156807-ground-confirmed
name: TIC 415156807
short_description: "Eclipsing binary near V345 Lac whose 8.33-day eclipses were pinned down from the ground"
claim: "TIC 415156807 (V = 11.92, Gaia DR3 2004869675569704320) is a newly reported eclipsing binary with P = 8.3303663 ± 0.0000024 d. Resolved ground-based photometry from Setúbal, Portugal, on 2026 December 3–4 recorded a 5.0 ± 0.2 (stat) ± 0.3 (sys)% eclipse in the TIC 415156807 aperture and no matching eclipse in the brighter neighbor TIC 415156814, 32.6 arcsec away."
claim_type: new discovery
kind: eclipsing-binary
uat:
  - Eclipsing binary stars
  - Light curves
moving: false
discoverer: "Sean League, Alexandre Santana"
discovered_date: "2026-10-27"
viewer: data-plot
images:
  cutout: findings/assets/tic-415156807-ground-confirmed/finder_close.webp
  cutout_label: "Close finder chart, 8 × 8 arcmin, DSS2 red (N up, E left); TIC 415156807 marked in red, neighbor TIC 415156814 in magenta"
  fov_arcsec: 480
  survey: auto
  blink_surveys:
    - dss2
    - ps1
  scale_label: "1 arcmin bar"
  figure: findings/assets/tic-415156807-ground-confirmed/ground_lightcurve.webp
  figure_caption: "Ground-based differential light curves from Setúbal on 2026 December 3–4: TIC 415156807 (top) fades by about 5%, while TIC 415156814 (bottom) shows no eclipse."
coords:
  ra_deg: 337.200769
  dec_deg: 54.497020
  epoch_mjd: null
identifiers:
  - TIC 415156807
  - Gaia DR3 2004869675569704320
  - UCAC4 723-095827
  - GSC 03987-02271
  - 2MASS J22284817+5429495
summary_rows:
  - label: TESS ephemeris
    value: "P = 8.3303663 d"
    dim: "±0.0000024 d; T0 = BJD(TDB) 2458754.405362 ± 0.000359; 21 primary minima"
  - label: TESS sectors
    value: "16, 17, 56, 57, 76, 77, 83, 84"
    dim: "QLP full-frame-image light curves"
  - label: TESS depth
    value: "0.070 mag (blended)"
    dim: "down to 0.937 of blended aperture light; fade about 3.0 h"
  - label: Secondary dip
    value: "1.12% at phase 0.5"
    dim: "4.165 d alias not excluded"
  - label: Ground minimum
    value: "BJD(TDB) 2461378.46578"
    dim: "±0.00132; 2026-12-03 23:07:16 UTC; O−C −7.2 ± 2.0 min"
  - label: Ground depth
    value: "5.0%"
    dim: "±0.2% (stat) ±0.3% (sys); neighbor TIC 415156814: −0.05%"
viewer_data:
  plot:
    mode: timeseries
    title: "Ground-based light curves, Setúbal, 2026 December 3–4"
    x_label: "Hours from cycle-315 prediction (BJD(TDB) 2461378.470749)"
    y_label: "Relative flux change (%)"
    series:
      - label: "TIC 415156807 (ground, 120 s)"
        color: '#163f62'
        style: points
        points:
        - [-2.869, 0.582]
        - [-2.836, 0.338]
        - [-2.802, -0.053]
        - [-2.769, -0.107]
        - [-2.735, 0.053]
        - [-2.702, 0.26]
        - [-2.668, -1.032]
        - [-2.635, 0.886]
        - [-2.602, -0.636]
        - [-2.568, -0.155]
        - [-2.535, -0.643]
        - [-2.501, 0.226]
        - [-2.468, -0.53]
        - [-2.434, -0.687]
        - [-2.401, -0.67]
        - [-2.368, -0.237]
        - [-2.334, -0.071]
        - [-2.301, -0.251]
        - [-2.267, -0.31]
        - [-2.234, 0.715]
        - [-2.2, -0.789]
        - [-2.167, -0.772]
        - [-2.134, -1.68]
        - [-2.1, -0.949]
        - [-2.067, -1.008]
        - [-2.033, -0.909]
        - [-2, -0.833]
        - [-1.966, -1.825]
        - [-1.933, -0.583]
        - [-1.9, -0.666]
        - [-1.866, -1.83]
        - [-1.833, -0.952]
        - [-1.799, -1.008]
        - [-1.766, -1.283]
        - [-1.732, -1.046]
        - [-1.699, -1.415]
        - [-1.665, -1.855]
        - [-1.632, -1.541]
        - [-1.599, -1.874]
        - [-1.565, -2.058]
        - [-1.532, -3.343]
        - [-1.498, -2.314]
        - [-1.465, -2.256]
        - [-1.431, -3.141]
        - [-1.398, -1.416]
        - [-1.365, -1.336]
        - [-1.331, -1.951]
        - [-1.298, -2.467]
        - [-1.264, -2.799]
        - [-1.231, -3.182]
        - [-1.197, -3.356]
        - [-1.164, -3.662]
        - [-1.131, -2.949]
        - [-1.097, -3.758]
        - [-1.064, -3.781]
        - [-1.03, -3.54]
        - [-0.997, -3.561]
        - [-0.963, -4.778]
        - [-0.93, -4.216]
        - [-0.897, -3.711]
        - [-0.863, -3.982]
        - [-0.83, -4.939]
        - [-0.796, -3.516]
        - [-0.763, -4.313]
        - [-0.729, -4.172]
        - [-0.696, -3.896]
        - [-0.663, -3.843]
        - [-0.629, -5.254]
        - [-0.596, -5.252]
        - [-0.562, -5.137]
        - [-0.529, -4.699]
        - [-0.495, -4.816]
        - [-0.462, -4.807]
        - [-0.429, -5.064]
        - [-0.395, -4.366]
        - [-0.362, -4.489]
        - [-0.328, -4.67]
        - [-0.295, -3.778]
        - [-0.261, -5.715]
        - [-0.228, -4.694]
        - [-0.194, -5.193]
        - [-0.161, -5.899]
        - [-0.128, -5.425]
        - [-0.094, -4.889]
        - [-0.061, -5.072]
        - [-0.027, -5.155]
        - [0.006, -4.207]
        - [0.04, -5.74]
        - [0.073, -5.393]
        - [0.107, -5.363]
        - [0.14, -5.669]
        - [0.173, -4.256]
        - [0.207, -4.846]
        - [0.24, -5.652]
        - [0.274, -4.698]
        - [0.307, -4.153]
        - [0.341, -5.758]
        - [0.374, -3.675]
        - [0.408, -5.694]
        - [0.441, -4.51]
        - [0.475, -3.704]
        - [0.508, -4.495]
        - [0.541, -3.31]
        - [0.575, -4.161]
        - [0.608, -3.936]
        - [0.642, -2.895]
        - [0.675, -4.279]
        - [0.709, -3.88]
        - [0.742, -3.601]
        - [0.776, -3.661]
        - [0.809, -4.022]
        - [0.842, -3.553]
        - [0.876, -3.363]
        - [0.909, -3.746]
        - [0.943, -3.295]
        - [0.976, -3.554]
        - [1.01, -3.948]
        - [1.043, -3.419]
        - [1.077, -3.312]
        - [1.11, -2.538]
        - [1.144, -1.677]
        - [1.177, -2.351]
        - [1.21, -2.519]
        - [1.244, -0.912]
        - [1.277, -2.089]
        - [1.311, -1.884]
        - [1.344, -1.962]
        - [1.378, -2.967]
        - [1.411, -2.066]
        - [1.444, -1.014]
        - [1.478, -1.387]
        - [1.511, -2.397]
        - [1.545, -2.389]
        - [1.578, -0.971]
        - [1.612, -2.673]
        - [1.645, -2.194]
        - [1.678, -0.867]
        - [1.712, -0.752]
        - [1.745, -1.181]
        - [1.779, -1.514]
        - [1.812, 0.362]
        - [1.846, 0.328]
      - label: "TIC 415156814, 32.6 arcsec neighbor (ground, 120 s)"
        color: '#8a8a8a'
        style: points
        points:
        - [-2.869, 0.686]
        - [-2.836, -0.747]
        - [-2.802, -0.663]
        - [-2.769, -1.041]
        - [-2.735, 0.236]
        - [-2.702, -0.296]
        - [-2.668, 0.058]
        - [-2.635, 0.424]
        - [-2.602, 0.049]
        - [-2.568, -0.348]
        - [-2.535, -0.642]
        - [-2.501, 0.463]
        - [-2.468, -0.639]
        - [-2.434, 0.302]
        - [-2.401, -0.186]
        - [-2.368, -0.91]
        - [-2.334, 0.502]
        - [-2.301, 0.031]
        - [-2.267, -0.649]
        - [-2.234, 0.856]
        - [-2.2, 0.133]
        - [-2.167, -0.294]
        - [-2.134, -0.307]
        - [-2.1, 0.677]
        - [-2.067, 0.447]
        - [-2.033, 0.586]
        - [-2, -0.12]
        - [-1.966, -0.441]
        - [-1.933, 0.518]
        - [-1.9, 0.07]
        - [-1.866, -0.983]
        - [-1.833, 0.58]
        - [-1.799, 0.892]
        - [-1.766, 0.108]
        - [-1.732, -0.528]
        - [-1.699, -0.308]
        - [-1.665, -0.637]
        - [-1.632, -0.479]
        - [-1.599, 0.198]
        - [-1.565, 0.195]
        - [-1.532, -0.439]
        - [-1.498, -0.551]
        - [-1.465, 0.174]
        - [-1.431, 0.585]
        - [-1.398, 0.003]
        - [-1.365, 0.455]
        - [-1.331, 0.593]
        - [-1.298, -0.546]
        - [-1.264, -0.645]
        - [-1.231, -0.539]
        - [-1.197, -0.054]
        - [-1.164, -0.701]
        - [-1.131, -0.523]
        - [-1.097, -0.561]
        - [-1.064, -0.89]
        - [-1.03, -0.507]
        - [-0.997, -0.256]
        - [-0.963, -0.797]
        - [-0.93, 0.032]
        - [-0.897, 0.132]
        - [-0.863, -0.448]
        - [-0.83, -0.585]
        - [-0.796, -0.316]
        - [-0.763, -0.984]
        - [-0.729, -0.069]
        - [-0.696, -0.436]
        - [-0.663, 0.081]
        - [-0.629, -1.005]
        - [-0.596, -0.029]
        - [-0.562, -0.056]
        - [-0.529, 0.186]
        - [-0.495, -0.673]
        - [-0.462, 0.684]
        - [-0.429, 0.186]
        - [-0.395, 0.01]
        - [-0.362, -0.559]
        - [-0.328, 0.626]
        - [-0.295, -0.22]
        - [-0.261, -0.557]
        - [-0.228, 0.495]
        - [-0.194, 0.488]
        - [-0.161, -0.978]
        - [-0.128, 0.031]
        - [-0.094, 0.883]
        - [-0.061, 0.328]
        - [-0.027, 0.459]
        - [0.006, 1.067]
        - [0.04, -0.809]
        - [0.073, -0.57]
        - [0.107, -0.251]
        - [0.14, 0.29]
        - [0.173, -0.346]
        - [0.207, 0.173]
        - [0.24, -0.141]
        - [0.274, 0.334]
        - [0.307, 0.375]
        - [0.341, 0.317]
        - [0.374, 0.299]
        - [0.408, -0.03]
        - [0.441, -0.236]
        - [0.475, -0.436]
        - [0.508, -0.682]
        - [0.541, 0.049]
        - [0.575, -0.052]
        - [0.608, 0.052]
        - [0.642, 0.723]
        - [0.675, 0.43]
        - [0.709, 0.276]
        - [0.742, -0.003]
        - [0.776, -0.401]
        - [0.809, 0.791]
        - [0.842, 0.387]
        - [0.876, 1.548]
        - [0.909, 0.016]
        - [0.943, 0.262]
        - [0.976, -0.045]
        - [1.01, 0.414]
        - [1.043, 0.005]
        - [1.077, 0.331]
        - [1.11, -0.375]
        - [1.144, 1.135]
        - [1.177, -0.513]
        - [1.21, 0.355]
        - [1.244, 0.56]
        - [1.277, 0.743]
        - [1.311, 0.056]
        - [1.344, -0.263]
        - [1.378, -0.156]
        - [1.411, 0.175]
        - [1.444, -0.314]
        - [1.478, 0.203]
        - [1.511, -0.581]
        - [1.545, 0.013]
        - [1.578, -0.201]
        - [1.612, -0.342]
        - [1.645, 0.567]
        - [1.678, -0.501]
        - [1.712, 0.403]
        - [1.745, 0.875]
        - [1.779, -1.595]
        - [1.812, -1.607]
        - [1.846, -0.655]
reproduce:
  command: null
  files:
    - path: findings/code/tic-415156807-ground-confirmed/ground_lightcurves.csv
      label: "Ground-based differential photometry of TIC 415156807 (T1) and TIC 415156814 (T2), with local fits"
    - path: findings/code/tic-415156807-ground-confirmed/tess_primary_minima.csv
      label: "TESS primary minimum timings used for the ephemeris"
  repo: null
  data_inputs: "TESS QLP full-frame-image light curves from MAST (sectors 16, 17, 56, 57, 76, 77, 83, 84); ground-based series by A. Santana, STB Astro Observatory (MPC R40)"
credit:
  observed_by: "NASA TESS (QLP); Alexandre Santana, STB Astro Observatory (MPC R40), Setúbal, Portugal (ground-based photometry, 200 mm f/5 Newtonian, IMX533, UV–IR-cut filter)"
  measured_by: "Sean League (TESS minima and ephemeris); Alexandre Santana (AstroImageJ ground-based photometry)"
  found_by: "Sean League (TESS signal, research note of 27 October 2026); ground-based localization and timing by Sean League and Alexandre Santana"
data:
  survey: "TESS; ground-based photometry"
  release: "TESS Quick-Look Pipeline (QLP) FFI light curves; Gaia DR3"
  usage_rules: "Public NASA MAST and ESA Gaia archive products; ground-based data from the authors."
known_check:
  date: "2026-12-24"
  sources:
    - "SIMBAD (IDIA mirror), by TIC ID and 60 arcsec cone: object type Star; no eclipsing-binary or variable classification on the target. A separate Gaia DR3 eclipsing binary, Gaia DR3 2004869636897092608, lies 43 arcsec away"
    - "AAVSO VSX (VizieR B/vsx mirror at CfA), 90 arcsec cone: only Gaia DR3 2004869636897092608 (type E, P = 1.19777 d) at 43 arcsec; no VSX entry on TIC 415156807"
    - "ExoFOP-TESS: 0 TOIs, 0 CTOIs, 0 planet parameters, 0 files, 0 time-series observations"
    - "arXiv API, OpenAlex, Zenodo: 0 records matching TIC 415156807 or its aliases"
    - "Skydex llms.txt index, findings/*.md, and findings/_aliases.json: 0 matches by TIC ID, Gaia DR3 ID, or position (within 10 arcmin)"
    - "Sean's earlier checks (21 November 2026): not in the Villanova TESS EB catalogue; nearest catalogued EB 959 arcsec away"
  result: "No catalog, literature, or Skydex entry describes TIC 415156807 as an eclipsing binary as of 2026-12-24. The VSX/SIMBAD eclipsing binary 43 arcsec south is a different star with a different period (1.20 d versus 8.33 d)."
reported_to: "submitted to RNAAS, manuscript AAS85188 (2026-12-14), pending; not submitted to VSX"
---

## Plain-language summary
TIC 415156807 is a star in Lacerta that fades by about 5 percent every 8.33 days, the signature of two stars eclipsing each other. Because TESS pixels are large, a brighter neighbor blurred the satellite view, so a ground-based telescope in Portugal measured the two stars separately and showed that the fading belongs to TIC 415156807.

## Introduction
Sean League found a repeating 8.33-day dip on TIC 415156807 in public TESS QLP light curves while searching the field around V345 Lacertae (research note, 27 October 2026). The TESS aperture is blended: the TIC contamination ratio is 3.32, and TIC 415156814 (V = 10.05), 32.6 arcsec away, shows a roughly 1 percent dip at the same times.

## Methods
League timed 21 primary minima with the Kwee–van Woerden method in QLP light curves from sectors 16, 17, 56, 57, 76, 77, 83, and 84 (QUALITY = 0 only). Alexandre Santana observed both stars separately from STB Astro Observatory on 2026 December 3–4 with a 200 mm f/5 Newtonian, an IMX533 camera, and a UV–IR-cut filter (142 exposures of 120 s, 20:22–01:05 UTC), reduced in AstroImageJ with five comparison stars.

## Results
The weighted fit gives T0 = BJD(TDB) 2458754.405362 ± 0.000359 and P = 8.3303663 ± 0.0000024 d. On the ground, TIC 415156807 reached minimum at BJD(TDB) 2461378.46578 ± 0.00132, 7.2 ± 2.0 min earlier than the cycle-315 prediction, with a depth of 5.0 ± 0.2 (stat) ± 0.3 (sys)%. TIC 415156814 showed no eclipse (fitted depth −0.05%, 95% interval −0.37% to +0.31%), so the fading source lies within the TIC 415156807 aperture.

![Ground-based light curves of TIC 415156807 and TIC 415156814 from Setúbal](assets/tic-415156807-ground-confirmed/ground_lightcurve.webp)

## Discussion
A 1.12% dip at phase 0.5 means a 4.165-day period with alternating depths is not excluded. Gaia DR3 gives RUWE 9.43 and multiple image peaks in 88% of scans, so the eclipsing component inside the aperture is unresolved. The early minimum could be a clock offset, the incomplete post-eclipse baseline, or a real timing change; further resolved minima with a synchronized clock, including at phase 0.5, are the decisive next test.
