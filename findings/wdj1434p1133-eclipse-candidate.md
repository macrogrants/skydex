---
id: wdj1434p1133-eclipse-candidate
name: "WDJ143449.08+113322.38 (Gaia DR3 1178961307207633920), eclipses in ZTF and ATLAS"
short_description: "ZTF and ATLAS independently detected a white dwarf that fades out every 83 minutes, behind a brown dwarf candidate."
claim: "ZTF finds the white dwarf WDJ143449.08+113322.38 (G = 19.7) losing more than half its light for about 2.2 minutes every 1.381418 h and dropping out of sight in between, and ATLAS independently shows the same eclipses at the period and phase ZTF predicts (87 exposures on 86 nights, 91 ± 6% of the light lost). The companion is a brown dwarf candidate: no infrared light from a red dwarf is seen, but without a spectrum an old cataclysmic variable is not ruled out."
claim_type: new discovery
kind: eclipsing-white-dwarf
uat:
  - White dwarf stars
  - Eclipsing binary stars
  - Brown dwarfs
  - Compact binary stars
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude)"
discovered_date: "2026-12-22"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
coords:
  ra_deg: 218.704536
  dec_deg: 11.556166
  epoch_mjd: null
identifiers:
  - "Gaia DR3 1178961307207633920"
  - "Gaia DR4 1178961307207633920"
  - "WDJ143449.08+113322.38"
  - "SDSS J143449.08+113322.3"
  - "TIC 1000067779"
  - "ZTF18abafdrf"
  - "GALEX J143449.1+113322"
summary_rows:
  - label: Period
    value: "1.3814183 h (82.885 min)"
    dim: "Mid-eclipse BJD_TDB 2459374.73038, ZTF and ATLAS together. Predictions are good to a few seconds"
  - label: ATLAS
    value: "91 ± 6% of the light lost"
    dim: "87 exposures within 1 min of the mid-eclipse times ZTF predicts, on 86 nights from 2017 to 2026"
  - label: ZTF
    value: "gone in 36 of 46 exposures"
    dim: "33 eclipses on 33 nights in g, r and i; the star was found here. Away from the eclipse 6% are missing"
  - label: Eclipse width
    value: "2.2 min at half depth"
    dim: "95% range 2.06 to 2.35 min, both surveys fitted together after the folded data had been seen"
  - label: Later ZTF alerts
    value: "11 more eclipses, all on time"
    dim: "12 alerts from after the searched data ended, all within 1.5 min of predicted mid-eclipse"
  - label: Red dwarf companion
    value: "none seen, down to M9"
    dim: "UKIDSS Y is 6 ± 10% below a lone white dwarf. An M9 dwarf would add about 70%"
viewer_data:
  plot:
    mode: phase
    x_label: "Minutes from the mid-eclipse ZTF predicts"
    y_label: "Light (1 = normal)"
    series:
      - label: "ATLAS, averages over half a minute"
        points: [[-5.82, 0.980, 0.221], [-5.15, 0.872, 0.251], [-4.89, 0.936, 0.200], [-4.13, 0.591, 0.245], [-3.67, 1.124, 0.184], [-3.20, 1.012, 0.311], [-2.76, 0.887, 0.221], [-2.24, 0.810, 0.170], [-0.66, 0.205, 0.113], [-0.21, 0.037, 0.105], [0.27, 0.067, 0.112], [0.67, 0.046, 0.116], [2.21, 0.681, 0.162], [3.28, 1.021, 0.137], [3.77, 0.913, 0.141], [4.22, 0.757, 0.210], [4.77, 1.316, 0.236], [5.20, 1.285, 0.184], [5.73, 1.054, 0.178]]
      - label: "ZTF g"
        points: [[-5.96, 1.278, 0.106], [-5.88, 1.112, 0.103], [-5.76, 0.938, 0.102], [-5.75, 0.983, 0.103], [-5.68, 0.973, 0.099], [-5.60, 0.957, 0.103], [-5.60, 0.942, 0.099], [-5.57, 1.074, 0.102], [-5.41, 1.424, 0.109], [-5.36, 1.062, 0.102], [-5.16, 0.966, 0.100], [-4.78, 1.041, 0.102], [-4.70, 1.041, 0.105], [-4.58, 0.915, 0.099], [-4.57, 1.020, 0.100], [-4.25, 0.992, 0.100], [-4.18, 1.259, 0.106], [-4.07, 0.999, 0.104], [-4.05, 0.934, 0.102], [-3.83, 0.877, 0.101], [-3.76, 1.004, 0.101], [-3.60, 1.133, 0.103], [-3.59, 1.036, 0.105], [-3.53, 0.887, 0.101], [-3.52, 0.989, 0.100], [-3.05, 0.778, 0.097], [-3.04, 0.951, 0.103], [-2.82, 1.119, 0.106], [-2.76, 0.983, 0.100], [-2.74, 0.986, 0.100], [-2.57, 0.998, 0.100], [-2.45, 1.000, 0.104], [-2.28, 1.069, 0.102], [-2.24, 0.984, 0.100], [-2.22, 0.841, 0.096], [-2.20, 1.038, 0.101], [-1.91, 1.064, 0.105], [-1.89, 1.000, 0.104], [-1.68, 1.427, 0.108], [-1.60, 0.834, 0.096], [-1.53, 0.755, 0.097], [-1.50, 1.038, 0.104], [-1.46, 0.907, 0.102], [-1.42, 1.026, 0.105], [-1.06, 0.528, 0.086], [-1.00, 0.559, 0.088], [-0.79, 0.461, 0.080], [-0.75, 0.382, 0.069], [0.98, 0.404, 0.075], [1.30, 0.780, 0.094], [1.46, 0.905, 0.098], [1.54, 0.893, 0.101], [1.68, 0.843, 0.099], [1.72, 1.048, 0.105], [1.83, 0.910, 0.098], [1.89, 0.898, 0.098], [2.01, 1.051, 0.102], [2.04, 1.057, 0.102], [2.06, 0.917, 0.102], [2.06, 0.958, 0.103], [2.19, 0.799, 0.095], [2.31, 0.899, 0.101], [2.70, 0.861, 0.101], [2.81, 0.914, 0.102], [2.86, 1.091, 0.103], [2.91, 0.945, 0.115], [2.93, 0.933, 0.099], [3.18, 1.036, 0.105], [3.21, 1.125, 0.107], [3.24, 1.021, 0.104], [3.36, 0.943, 0.102], [3.53, 1.030, 0.104], [3.62, 1.111, 0.106], [3.64, 1.032, 0.105], [3.75, 1.045, 0.101], [3.82, 0.982, 0.103], [3.82, 1.479, 0.109], [3.95, 1.121, 0.106], [3.97, 0.976, 0.103], [3.99, 0.966, 0.103], [4.13, 0.988, 0.100], [4.19, 1.282, 0.109], [4.42, 1.374, 0.110], [4.72, 0.981, 0.100], [4.74, 0.983, 0.103], [4.96, 1.066, 0.105], [4.99, 1.038, 0.101], [5.21, 1.043, 0.105], [5.36, 1.016, 0.104], [5.43, 1.049, 0.105], [5.57, 0.943, 0.099], [5.65, 1.038, 0.104], [5.77, 1.033, 0.105], [5.99, 0.914, 0.102]]
      - label: "ZTF r"
        points: [[-5.48, 1.117, 0.108], [-5.46, 1.064, 0.107], [-5.39, 0.956, 0.104], [-5.35, 1.072, 0.111], [-5.33, 1.106, 0.108], [-5.26, 1.049, 0.110], [-5.12, 0.943, 0.108], [-5.12, 0.920, 0.107], [-5.11, 1.000, 0.110], [-5.07, 0.960, 0.108], [-5.05, 0.853, 0.097], [-5.00, 0.925, 0.103], [-4.96, 1.006, 0.106], [-4.86, 0.909, 0.107], [-4.84, 1.578, 0.121], [-4.76, 1.029, 0.106], [-4.54, 1.059, 0.111], [-4.51, 1.033, 0.106], [-4.35, 1.063, 0.111], [-4.32, 0.905, 0.103], [-3.91, 0.974, 0.109], [-3.85, 0.975, 0.105], [-3.81, 1.037, 0.106], [-3.78, 1.445, 0.118], [-3.73, 0.936, 0.101], [-3.63, 1.064, 0.111], [-3.50, 1.012, 0.110], [-3.41, 1.121, 0.107], [-3.08, 0.900, 0.106], [-3.07, 1.019, 0.106], [-2.78, 0.910, 0.103], [-2.74, 1.155, 0.113], [-2.73, 0.903, 0.103], [-2.64, 0.816, 0.100], [-2.57, 1.010, 0.105], [-2.41, 0.926, 0.103], [-2.06, 1.042, 0.110], [-2.06, 1.120, 0.107], [-2.00, 1.227, 0.114], [-1.96, 1.044, 0.111], [-1.90, 0.956, 0.104], [-1.89, 1.071, 0.106], [-1.87, 0.838, 0.101], [-1.83, 0.701, 0.099], [-1.82, 0.999, 0.109], [-1.74, 0.633, 0.093], [-1.54, 0.750, 0.102], [-1.46, 0.865, 0.105], [-1.46, 0.986, 0.109], [-1.40, 0.455, 0.083], [-1.36, 0.803, 0.104], [-1.15, 0.812, 0.104], [-1.13, 0.635, 0.092], [0.96, 0.481, 0.082], [1.01, 0.738, 0.101], [1.02, 0.243, 0.056], [1.20, 0.476, 0.085], [1.29, 0.587, 0.090], [1.31, 0.853, 0.101], [1.42, 0.728, 0.101], [1.44, 0.869, 0.106], [1.56, 1.018, 0.110], [1.62, 0.991, 0.105], [1.74, 1.287, 0.111], [1.80, 1.095, 0.107], [1.83, 0.881, 0.106], [1.87, 0.985, 0.109], [1.87, 0.932, 0.104], [1.89, 0.967, 0.109], [2.00, 1.077, 0.111], [2.07, 0.909, 0.107], [2.08, 1.113, 0.108], [2.13, 1.000, 0.105], [2.13, 0.957, 0.108], [2.29, 1.041, 0.106], [2.31, 1.065, 0.107], [2.60, 1.211, 0.109], [2.64, 0.979, 0.109], [2.69, 1.119, 0.108], [2.74, 0.906, 0.103], [2.75, 0.786, 0.103], [2.97, 1.015, 0.106], [3.00, 1.087, 0.107], [3.03, 1.156, 0.109], [3.06, 1.102, 0.108], [3.20, 1.163, 0.112], [3.21, 1.041, 0.110], [3.25, 0.946, 0.101], [3.40, 0.931, 0.104], [3.45, 1.034, 0.110], [3.63, 0.971, 0.108], [3.67, 0.907, 0.103], [3.74, 0.932, 0.103], [3.80, 1.045, 0.111], [4.00, 0.976, 0.104], [4.14, 1.129, 0.112], [4.36, 0.756, 0.102], [4.38, 0.966, 0.109], [4.60, 1.021, 0.105], [4.69, 1.054, 0.107], [4.86, 0.941, 0.104], [4.88, 1.001, 0.105], [4.91, 1.076, 0.111], [5.04, 1.021, 0.105], [5.07, 1.152, 0.113], [5.11, 1.279, 0.111], [5.14, 1.041, 0.106], [5.23, 0.877, 0.102], [5.24, 0.997, 0.109], [5.36, 1.100, 0.111], [5.38, 1.029, 0.110], [5.40, 0.868, 0.101], [5.40, 1.093, 0.112], [5.51, 0.951, 0.104], [5.65, 0.974, 0.109], [5.67, 0.929, 0.104], [5.73, 1.062, 0.110], [5.84, 1.104, 0.108], [6.00, 0.991, 0.105]]
      - label: "ZTF i"
        points: [[-5.95, 0.936, 0.129], [-5.68, 1.111, 0.138], [-5.39, 0.719, 0.110], [-4.87, 0.972, 0.132], [-4.69, 1.060, 0.127], [-4.19, 1.260, 0.133], [-4.03, 0.924, 0.128], [-3.79, 1.147, 0.130], [-2.88, 0.785, 0.114], [-2.75, 0.816, 0.122], [-2.32, 0.831, 0.122], [-2.09, 0.967, 0.124], [-1.79, 0.933, 0.122], [-1.54, 0.620, 0.101], [1.21, 0.637, 0.106], [1.36, 0.963, 0.123], [1.47, 0.603, 0.103], [1.51, 1.098, 0.138], [1.62, 1.382, 0.150], [1.95, 1.016, 0.125], [2.39, 0.982, 0.132], [2.44, 0.969, 0.131], [3.51, 0.931, 0.122], [3.72, 0.983, 0.124], [3.73, 0.761, 0.113], [3.77, 0.802, 0.115], [3.89, 1.793, 0.165], [3.96, 0.810, 0.122], [3.97, 1.067, 0.128], [4.17, 1.311, 0.147], [5.03, 1.006, 0.133], [5.37, 0.948, 0.122], [5.56, 1.048, 0.126], [5.72, 1.020, 0.126]]
      - label: "ZTF, not detected: fainter than this"
        points: [[-5.22, 0.310], [-4.87, 0.525], [-1.85, 0.236], [-1.44, 0.458], [-1.03, 0.455], [-0.95, 0.252], [-0.89, 0.465], [-0.80, 0.256], [-0.77, 0.360], [-0.72, 0.484], [-0.69, 0.306], [-0.49, 0.351], [-0.35, 0.288], [-0.35, 0.358], [-0.26, 0.234], [-0.21, 0.224], [-0.20, 0.427], [-0.17, 0.188], [-0.15, 0.240], [-0.11, 0.412], [-0.04, 0.412], [-0.02, 0.266], [-0.00, 0.331], [0.01, 0.239], [0.04, 0.521], [0.14, 0.615], [0.17, 0.282], [0.26, 0.364], [0.41, 0.531], [0.44, 0.374], [0.47, 0.220], [0.47, 0.486], [0.52, 0.581], [0.53, 0.207], [0.55, 0.254], [0.68, 0.336], [0.69, 0.554], [0.73, 0.189], [0.76, 0.626], [0.76, 0.452], [2.00, 0.507], [2.65, 0.472], [2.88, 0.366], [4.05, 0.327], [4.99, 0.322], [5.40, 0.395], [5.91, 0.575]]
reproduce:
  command: "python3 findings/code/wdj1434p1133-eclipse-candidate/verify.py"
  files:
    - path: findings/code/wdj1434p1133-eclipse-candidate/verify.py
      label: "Recomputes every count, for the star and three comparison stars"
    - path: findings/code/wdj1434p1133-eclipse-candidate/fit_eclipse.py
      label: "Eclipse width, period and companion size (needs numpy)"
    - path: findings/code/wdj1434p1133-eclipse-candidate/atlas_points.csv
      label: "Our ATLAS photometry, 1,144 exposures"
    - path: findings/code/wdj1434p1133-eclipse-candidate/atlas_comparison_points.csv
      label: "Three nearby stars on the same ATLAS exposures"
    - path: findings/code/wdj1434p1133-eclipse-candidate/ztf_points.csv
      label: "ZTF detections and usable non-detections"
    - path: findings/code/wdj1434p1133-eclipse-candidate/ztf_image_points.csv
      label: "Our photometry on ZTF images, in eclipse and at the control time"
    - path: findings/code/wdj1434p1133-eclipse-candidate/gaia_panstarrs_points.csv
      label: "All Gaia DR4 and Pan-STARRS epochs"
    - path: findings/code/wdj1434p1133-eclipse-candidate/ztf_alerts.csv
      label: "ZTF alerts against the predicted eclipse times"
    - path: findings/code/wdj1434p1133-eclipse-candidate/checks.csv
      label: "Checks on this star and their results"
    - path: findings/code/wdj1434p1133-eclipse-candidate/colour_check.csv
      label: "Archival colours against a lone white dwarf"
    - path: findings/code/wdj1434p1133-eclipse-candidate/searches.json
      label: "Log of the catalogue and literature searches"
  data_inputs: "ZTF public data release 23 light curves and exposure tables; ZTF public alerts through ALeRCE; public ZTF and ATLAS images, measured by us; Gaia DR4 and Pan-STARRS DR2 epoch photometry; UKIDSS LAS catalogue"
credit:
  observed_by: "ZTF; ATLAS"
  measured_by: "ZTF pipeline (ZTF light curves); Josh Ludan with AI agents (photometry on ATLAS and ZTF images)"
  found_by: "Josh Ludan, with AI agents (Claude)"
data:
  survey: "ZTF; ATLAS"
  release: "ZTF DR23 and public ZTF images; ATLAS public image archive"
  usage_rules: "Public data"
known_check:
  date: "2026-12-22"
  sources: ["Skydex", "VSX", "VizieR", "SIMBAD", "NASA ADS", "Gaia DR4", "Zenodo", "arXiv", "ALeRCE"]
  result: "2026-12-22. No eclipse or period is reported for this star in VSX, 37 VizieR catalogues of variable stars, white dwarfs and binaries, ADS full text by Gaia, WDJ, GALEX, SDSS, TIC and ZTF names, Zenodo, or 48 papers on eclipsing and variable white dwarfs. One catalogue (VizieR J/A+A/705/A247) classes its ZTF light curve as non-variable, and six list it as a quasar or quasar candidate, which its 8.9 sigma Gaia parallax and its proper motion rule out. SIMBAD lists a white dwarf candidate (WD?). Gaia DR4 gives it no variability class. It has had a public ZTF alert name, ZTF18abafdrf, since 2018; the ALeRCE broker's light-curve classifier puts cataclysmic variable or nova first (0.32), its other classifiers disagree, none puts an eclipsing type first, and its automatic periods do not match. On Skydex (main and open submissions at 14:34 EST), no entry holds it by id, name or position, including the two large white dwarf searches merged that day, ztf-dr24-hats-30m-compact-stars-survey (PR 2972) and gaia-dr4-allsky-epoch-astrometry-photometry-survey (PR 2976). Not checked: the ZTF Variability Archive (arXiv:2611.16166), which lists automatic periods behind a login. Full log: findings/code/wdj1434p1133-eclipse-candidate/searches.json."
reported_to: "not yet"
---

## Plain-language summary

Every 83 minutes, a faint white dwarf loses more than half its light for about two minutes and briefly disappears. Something about the size of Jupiter, probably a brown dwarf, passes in front of it on each orbit.

## Introduction

White dwarfs with dark companions and periods under two hours are rare. Short eclipses of faint stars are easily missed, because most exposures inside them record nothing.

## Methods

We searched public ZTF light curves of 125,588 white dwarf candidates for short repeating dips, counting usable exposures that recorded nothing. We then measured this star ourselves on public images from ATLAS, a separate telescope network, at the times ZTF predicts and around the rest of the orbit. This tests a known period; it is not a blind search. We give no rate here for how often this ATLAS test confirms an ordinary white dwarf by mistake. Three nearby stars on the same ATLAS exposures show no eclipse, and neither does this star at 32 other orbital phases. Those leave out phases near half and quarter orbits; ZTF shows no eclipse there.

## Results

**ATLAS shows the eclipses.** Its 87 exposures within a minute of a predicted mid-eclipse are on average 91 ± 6% below the star's normal level in ATLAS (45 ± 1 μJy in cyan, 43 ± 1 μJy in orange). Twenty of them, taken after the searched ZTF data end, average 86 ± 10% below.

| Survey | Counted as faint | In eclipse | Away from it |
|---|---|---|---|
| ATLAS cyan | under half the normal light | 20 of 20 | 9 of 187 |
| ATLAS orange | under half the normal light | 54 of 67 | 119 of 801 |
| ZTF light curve, g, r, i | not detected | 36 of 46 | 104 of 1,818 |

On ZTF's own images the star is faint in 24 of 24 usable exposures during predicted eclipses and in 0 of 28 at a control time. All five Gaia DR4 and Pan-STARRS measurements inside the eclipse fit it too. The period is not half, double or a daily alias of the true one.

## Discussion

The eclipse length sets a smallest companion size of about 0.04 solar radii. The slow ingress fits 0.05 to 0.07 for a white dwarf of 0.42 solar masses and 0.08 to 0.11 for 0.60. Brown dwarfs and the smallest stars measure about 0.08 to 0.10, which fits a white dwarf of about 0.5 to 0.6. At 0.60 a light brown dwarf (0.03 solar masses) would fill its Roche lobe and should be losing gas. A red dwarf is unlikely: UKIDSS shows no extra light, where even the faintest (M9) would add about 70% in the Y band. A second white dwarf that large would be hot, and would still be seen during the eclipse.

The white dwarf's mass is assumed: we know of no spectrum. The period is close to the shortest that cataclysmic variables reach, about 80 minutes, so an old one with a brown dwarf donor could look similar.

Survey pictures show one point-like star, and the nearest measured neighbour, 6.4 arcseconds away, could cause a dip of at most 8%.

One spectrum of the hydrogen lines from an 8-metre telescope would settle it: broad emission means a cataclysmic variable, absorption alone a quiet pair.
