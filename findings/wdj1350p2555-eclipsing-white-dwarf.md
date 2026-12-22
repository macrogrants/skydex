---
id: wdj1350p2555-eclipsing-white-dwarf
name: "WDJ135057.39+255554.50 (Gaia DR3 1450496114687715968), eclipses in ZTF and ATLAS"
short_description: "ZTF and ATLAS independently detected eclipses of a white dwarf every 105.5 min, by a brown dwarf candidate."
claim: "ZTF finds the white dwarf WDJ135057.39+255554.50 (G = 17.6) losing up to about a fifth of its light in dips 1.4 minutes wide every 1.758372 h, and ATLAS independently shows the same eclipses at the period and phase ZTF predicts (60 exposures on 60 nights, mean drop 13.9 ± 1.0%). The companion is a brown dwarf candidate: the eclipse lasts too long for a second white dwarf, and the infrared light leaves no room for a red dwarf."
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
  ra_deg: 207.738922
  dec_deg: 25.931662
  epoch_mjd: null
identifiers:
  - "Gaia DR3 1450496114687715968"
  - "Gaia DR4 1450496114687715968"
  - "WDJ135057.39+255554.50"
  - "SDSS J135057.37+255554.4"
  - "TIC 1000601924"
  - "ZTF18acycqph"
  - "AllWISE J135057.34+255553.8"
summary_rows:
  - label: Period
    value: "1.758372 h (105.502 min)"
    dim: "Mid-eclipse BJD_TDB 2459329.84426, ZTF and ATLAS together. Predictions are good to a few seconds"
  - label: ATLAS
    value: "13.9 ± 1.0% mean drop"
    dim: "60 exposures within 1 min of the mid-eclipse times ZTF predicts, on 60 nights from 2016 to 2026"
  - label: ZTF
    value: "26 of 26 points faint"
    dim: "ZTF light curve, same window, 25 nights; the star was found here"
  - label: Eclipse
    value: "1.4 min wide, 22% deep"
    dim: "Width at half depth, 95% range 1.23 to 1.54 min. Partial, with the same depth in five filters"
  - label: Companion
    value: "0.06 to 0.10 solar radii"
    dim: "95% range for a dark companion of 0.03 to 0.06 solar masses"
  - label: Red dwarf companion
    value: "none seen, down to M9"
    dim: "UKIDSS K is 13 ± 16% above a lone white dwarf. An M9 dwarf would add about 200%"
viewer_data:
  plot:
    mode: phase
    x_label: "Minutes from the mid-eclipse ZTF predicts"
    y_label: "Light (1 = normal)"
    series:
      - label: "ZTF g"
        points: [[-5.55, 1.012, 0.020], [-5.54, 1.012, 0.020], [-5.07, 0.985, 0.019], [-4.96, 0.972, 0.019], [-4.78, 1.026, 0.020], [-4.76, 0.989, 0.020], [-4.69, 1.004, 0.020], [-4.22, 0.997, 0.020], [-4.11, 0.988, 0.020], [-4.10, 1.006, 0.020], [-3.58, 0.997, 0.020], [-3.12, 0.987, 0.020], [-2.76, 0.991, 0.020], [-2.70, 1.009, 0.020], [-2.20, 0.977, 0.019], [-2.14, 0.996, 0.020], [-1.93, 0.997, 0.020], [-1.89, 1.003, 0.020], [-1.88, 0.980, 0.019], [-1.74, 1.028, 0.020], [-1.64, 1.025, 0.020], [-1.41, 0.991, 0.020], [-1.39, 0.973, 0.019], [-1.06, 0.942, 0.019], [-0.87, 0.899, 0.019], [-0.79, 0.933, 0.019], [-0.68, 0.860, 0.018], [-0.57, 0.861, 0.019], [-0.28, 0.798, 0.018], [0.31, 0.828, 0.018], [0.61, 0.963, 0.019], [0.64, 0.907, 0.019], [0.90, 0.934, 0.019], [1.00, 0.985, 0.019], [1.17, 1.014, 0.020], [1.23, 0.995, 0.020], [1.80, 0.992, 0.020], [1.81, 0.966, 0.019], [1.83, 0.990, 0.020], [1.95, 0.994, 0.020], [2.37, 0.976, 0.019], [2.49, 0.988, 0.020], [2.70, 0.993, 0.020], [2.87, 0.972, 0.019], [3.08, 0.987, 0.019], [3.20, 0.990, 0.020], [3.20, 0.984, 0.019], [3.91, 0.991, 0.020], [4.61, 1.036, 0.020], [4.65, 1.020, 0.020], [4.97, 1.005, 0.020], [5.01, 0.974, 0.019], [5.01, 1.000, 0.020], [5.14, 1.004, 0.020], [5.24, 0.974, 0.019], [5.44, 1.003, 0.020], [5.85, 0.993, 0.020]]
      - label: "ZTF r"
        points: [[-5.79, 0.993, 0.028], [-5.25, 0.942, 0.028], [-4.97, 1.000, 0.028], [-4.75, 1.047, 0.029], [-4.66, 0.967, 0.028], [-4.58, 0.998, 0.028], [-4.32, 0.910, 0.028], [-4.08, 0.973, 0.028], [-4.06, 1.003, 0.028], [-3.71, 0.943, 0.024], [-3.55, 0.979, 0.028], [-3.46, 1.032, 0.029], [-3.42, 1.005, 0.029], [-3.25, 0.985, 0.028], [-2.70, 1.029, 0.029], [-2.56, 0.978, 0.028], [-2.36, 0.947, 0.028], [-2.22, 0.989, 0.028], [-2.11, 0.991, 0.028], [-1.97, 1.004, 0.028], [-1.86, 0.986, 0.028], [-1.74, 0.984, 0.028], [-1.61, 0.989, 0.028], [-1.42, 0.956, 0.028], [-1.41, 0.955, 0.028], [-1.36, 0.965, 0.028], [-1.22, 0.980, 0.028], [-1.21, 0.959, 0.028], [-1.18, 0.939, 0.024], [-0.92, 0.902, 0.027], [-0.68, 0.855, 0.027], [-0.65, 0.865, 0.027], [-0.55, 0.794, 0.026], [-0.45, 0.825, 0.027], [-0.38, 0.797, 0.026], [0.02, 0.869, 0.027], [0.02, 0.775, 0.026], [0.28, 0.832, 0.027], [0.31, 0.826, 0.027], [0.39, 0.917, 0.028], [0.43, 0.881, 0.027], [0.53, 0.840, 0.027], [0.60, 0.900, 0.027], [0.65, 0.947, 0.028], [1.02, 0.968, 0.028], [1.05, 0.923, 0.028], [1.27, 1.004, 0.028], [1.30, 0.993, 0.028], [1.33, 0.994, 0.028], [1.41, 0.993, 0.028], [1.68, 1.016, 0.029], [1.79, 0.977, 0.028], [2.10, 0.982, 0.024], [2.15, 0.974, 0.028], [2.17, 1.044, 0.029], [2.36, 0.992, 0.028], [2.37, 0.970, 0.028], [2.48, 0.961, 0.028], [2.63, 0.989, 0.028], [2.75, 0.971, 0.024], [2.82, 1.003, 0.024], [3.13, 0.950, 0.028], [3.18, 1.015, 0.029], [3.22, 0.980, 0.028], [3.24, 0.991, 0.028], [3.26, 1.033, 0.029], [3.32, 0.984, 0.028], [3.82, 1.005, 0.029], [3.97, 1.001, 0.028], [4.01, 0.979, 0.028], [4.28, 0.998, 0.028], [4.41, 0.943, 0.028], [4.46, 1.082, 0.029], [4.56, 1.009, 0.029], [4.64, 0.986, 0.028], [5.01, 0.977, 0.028], [5.30, 0.991, 0.028], [5.32, 0.976, 0.028], [5.37, 0.966, 0.028], [5.68, 0.988, 0.028]]
      - label: "ZTF i"
        points: [[-5.94, 0.986, 0.040], [-5.92, 1.033, 0.041], [-5.86, 0.950, 0.040], [-4.70, 0.874, 0.038], [-3.99, 1.006, 0.040], [-3.96, 0.947, 0.039], [-1.48, 0.950, 0.040], [-0.66, 0.840, 0.038], [-0.28, 0.805, 0.037], [1.89, 0.944, 0.039], [2.72, 0.992, 0.040], [4.73, 0.994, 0.040], [4.76, 1.026, 0.041], [5.86, 1.030, 0.041]]
      - label: "ATLAS, averaged in time bins"
        points: [[-5.13, 0.990, 0.028], [-3.96, 1.027, 0.024], [-2.55, 1.039, 0.026], [-0.69, 0.884, 0.028], [-0.48, 0.847, 0.030], [-0.32, 0.847, 0.044], [-0.12, 0.795, 0.032], [0.06, 0.819, 0.032], [0.30, 0.870, 0.029], [0.55, 0.864, 0.025], [0.73, 0.921, 0.029], [2.42, 1.010, 0.027], [3.74, 0.975, 0.019], [5.31, 0.976, 0.014]]
reproduce:
  command: "python3 findings/code/wdj1350p2555-eclipsing-white-dwarf/verify.py"
  files:
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/verify.py
      label: "Recomputes every count, for the star and three comparison stars"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/fit_eclipse.py
      label: "Eclipse shape, colour test and companion size (needs numpy)"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/atlas_points.csv
      label: "Our ATLAS photometry, 1,064 exposures"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/atlas_official_points.csv
      label: "ATLAS's own forced photometry of the star, 4,684 exposures"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/atlas_comparison_points.csv
      label: "Three nearby stars on the same ATLAS exposures"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/ztf_points.csv
      label: "ZTF light curve, relative to the normal level"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/ztf_image_points.csv
      label: "Our photometry on ZTF images, in eclipse and at the control time"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/checks.csv
      label: "Checks on this star and their results"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/colour_check.csv
      label: "Archival colours against a lone white dwarf"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/neighbours.csv
      label: "Measured sources near the star"
    - path: findings/code/wdj1350p2555-eclipsing-white-dwarf/searches.json
      label: "Log of the catalogue and literature searches"
  data_inputs: "ZTF public data release 23 light curves; public ZTF and ATLAS images, measured by us; ATLAS forced photometry server (difference images); Pan-STARRS DR2, UKIDSS LAS, CatWISE2020 and Legacy Surveys DR10 catalogues"
credit:
  observed_by: "ZTF; ATLAS"
  measured_by: "ZTF pipeline (ZTF light curves); ATLAS forced photometry server; Josh Ludan with AI agents (photometry on ATLAS and ZTF images)"
  found_by: "Josh Ludan, with AI agents (Claude)"
data:
  survey: "ZTF; ATLAS"
  release: "ZTF DR23 and public ZTF images; ATLAS public image archive and forced photometry server"
  usage_rules: "Public data"
known_check:
  date: "2026-12-22"
  sources: ["Skydex", "VSX", "VizieR", "SIMBAD", "NASA ADS", "Gaia DR4", "Zenodo", "arXiv"]
  result: "2026-12-22. No eclipse or period is reported for this star in VSX, 37 VizieR catalogues of variable stars, white dwarfs and binaries, ADS full text by five name forms, Zenodo, or 48 papers on eclipsing and variable white dwarfs. Gaia DR4 classes it as a variable white dwarf, without a period; its tables of eclipsing binaries and compact companions do not list it. SIMBAD and LAMOST list a hydrogen (DA) white dwarf. On Skydex (main and open submissions at 14:13 EST), no entry holds it by id, name or position, including the two large white dwarf searches merged that day, ztf-dr24-hats-30m-compact-stars-survey (PR 2972) and gaia-dr4-allsky-epoch-astrometry-photometry-survey (PR 2976). Not checked: the ZTF Variability Archive (arXiv:2611.16166), which lists automatic periods behind a login. Full log: findings/code/wdj1350p2555-eclipsing-white-dwarf/searches.json."
reported_to: "not yet"
---

## Plain-language summary

A white dwarf about 730 light-years away dims by up to about a fifth for just over a minute, every hour and three quarters. Something about the size of Jupiter, probably a brown dwarf, passes partly in front of it.

## Introduction

White dwarfs with dark companions and periods under two hours are rare, and show what survives being swallowed by a dying star.

## Methods

We searched public ZTF light curves of 125,588 white dwarf candidates for short repeating dips. We then measured this star ourselves on public images from ATLAS, a separate telescope network, at the times ZTF predicts and around the orbit. This only tests a known period. Three nearby stars on the same exposures show no dip, nor does this star at 32 other orbital phases. Those leave out phases near half and quarter orbits; ZTF shows no eclipse there.

## Results

**ATLAS shows the eclipses.** Of 60 ATLAS exposures within a minute of predicted mid-eclipse, 39 are faint by more than twice the usual scatter, against 60 of 965 (6%) elsewhere. They average 13.9 ± 1.0% below the star's normal level in ATLAS (339 ± 1 μJy in cyan, 265 ± 1 μJy in orange).

ATLAS's own forced photometry shows the same dip (11.9 ± 1.1% in 93 exposures, including these 60) but is noisier: the median drop per visit is 1.48 times the noise, just under the 1.5 our usual test asks for.

On ZTF's own images the star is faint in 25 of 26 usable exposures during predicted eclipses and in 2 of 22 at a control time.

**The depth is the same in every colour.** The few exposures per filter catch different parts of a V-shaped dip, so simple averages differ. Fitted with one shape, chosen after seeing the data, the depths agree:

| Filter | g | r | i | ATLAS cyan | ATLAS orange |
|---|---|---|---|---|---|
| Light lost at mid-eclipse (%) | 21 ± 2 | 22 ± 2 | 22 ± 4 | 23 ± 2 | 22 ± 2 |

The period is not a half, double or daily alias.

## Discussion

A second white dwarf is unlikely: its eclipse would last 0.6 to 1.1 minutes at this depth, not 1.4. A dark object of 0.06 to 0.10 solar radii grazing the white dwarf fits. A red dwarf could be that size, but even the faintest (M9) would triple the K-band light, where UKIDSS shows 13 ± 16% extra. A brown dwarf fits best. Its mass is unmeasured; the sizes assume a white dwarf of about 0.4 solar masses.

The stacked Pan-STARRS i image shows a double core, a stacking fault: eight single exposures and SDSS show one star. Gaia lists nothing else within 27 arcseconds, and the only neighbour we measured (4.1 arcseconds away, r = 23.3) could cause a dip of at most 3%. It also falls in the WISE beam, so the 72 ± 18% extra light at 3.4 micron says little about the companion.

We give no rate here for how often this ATLAS test confirms an ordinary white dwarf by mistake.

Spectra through one orbit would settle it: the white dwarf's hydrogen lines should swing by 25 to 60 km/s each way for a brown dwarf, by over 120 km/s for a second white dwarf.
