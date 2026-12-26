---
id: epic-210951256-planet-candidate
name: "EPIC 210951256"
short_description: "Transit candidate of 1.0 Earth radii on a 7.8-day orbit around a bright Sun-like star, from K2 Campaign 4."
claim: "K2 Campaign 4 shows a 94 ppm transit signal of EPIC 210951256 (TIC 440691897) every 7.803 days, which makes it a planet candidate of 1.03 ± 0.07 Earth radii."
claim_type: candidate detection
status: candidate
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Transit photometry
moving: false
discoverer: "Nickolas Oberg (@obergnick), with Claude (Anthropic)"
discovered_date: "2026-12-26"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
coords:
  ra_deg: 57.375703
  dec_deg: 22.204260
  epoch_mjd: null
identifiers:
  - "EPIC 210951256"
  - "TIC 440691897"
  - "Gaia DR3 63960313671490432"
  - "Gaia DR4 63960313671490432"
summary_rows:
  - label: Period
    value: "7.8027 ± 0.0018 d"
    dim: "K2 Campaign 4"
  - label: Mid-transit
    value: "BJD_TDB 2457094.9069 ± 0.0050"
    dim: "Reference epoch of the fit"
  - label: Depth
    value: "94 ± 12 ppm"
    dim: "Published light curves; 122 ± 14 ppm in new photometry; transits of 3.6 h"
  - label: Radius
    value: "1.03 ± 0.07 Earth radii"
    dim: "Rp/Rs = 0.0087 ± 0.0005; 1.17 ± 0.08 with the depth of the new photometry"
  - label: Signal strength
    value: "8.6 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF; 8.5 sigma in new photometry"
  - label: Equilibrium temperature
    value: "1070 ± 40 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "6.1 ± 0.4%"
    dim: "TRICERATOPS, 12 runs; eclipsing-binary scenarios 0.01%"
  - label: Host star
    value: "G = 11.54, 6050 K, 1.08 ± 0.04 solar radii, 259 pc"
    dim: "Gaia DR4 and 2MASS; RUWE 1.00, radial velocity 72.7 ± 0.5 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "K2 Campaign 4, averages"
        points: [[-9.75, 15.1, 23.7], [-9.25, 35.3, 28.0], [-8.75, -6.8, 23.7], [-8.25, 22.3, 25.6], [-7.75, 26.1, 22.1], [-7.25, -21.0, 20.9], [-6.75, 3.3, 23.7], [-6.25, -16.3, 22.1], [-5.75, 31.8, 25.6], [-5.25, 10.6, 28.0], [-4.75, 27.9, 25.6], [-4.25, 28.4, 25.6], [-3.75, 28.3, 25.6], [-3.25, -7.8, 22.1], [-2.75, -34.2, 22.1], [-2.25, -9.8, 23.7], [-1.75, -13.2, 25.6], [-1.25, -73.3, 22.1], [-0.75, -97.5, 22.1], [-0.25, -112.5, 22.1], [0.25, -116.6, 23.7], [0.75, -64.8, 22.1], [1.25, -106.5, 25.6], [1.75, -21.7, 23.7], [2.25, -24.6, 25.6], [2.75, -0.5, 23.7], [3.25, -36.8, 23.7], [3.75, 15.8, 22.1], [4.25, 18.5, 22.1], [4.75, 19.4, 22.1], [5.25, -4.2, 23.7], [5.75, -3.6, 22.1], [6.25, -4.2, 23.7], [6.75, -13.6, 22.1], [7.25, -4.2, 22.1], [7.75, 4.4, 23.7], [8.25, 18.7, 19.8], [8.75, 39.9, 22.1], [9.25, 17.3, 20.9], [9.75, -26.2, 20.9]]
reproduce:
  command: "python findings/code/epic-210951256-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-210951256-planet-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-210951256-planet-candidate/joint_photometry.py
      label: New photometry from the public pixel file
    - path: findings/code/epic-210951256-planet-candidate/comparison_test.csv
      label: Chance signals and injected planets in 196 comparison stars
    - path: findings/code/epic-210951256-planet-candidate/folded_light_curve.csv
      label: Folded light curve
    - path: findings/code/epic-210951256-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-210951256-planet-candidate/joint_photometry_depths.csv
      label: Depth of each transit in the new photometry
    - path: findings/code/epic-210951256-planet-candidate/aperture_depths.csv
      label: Depth against aperture size
    - path: findings/code/epic-210951256-planet-candidate/triceratops_runs.csv
      label: False-positive probability, 12 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves and target pixel file of Campaign 4 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves; new photometry and transit fit by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Nickolas Oberg, with Claude (Anthropic)"
data:
  survey: "K2"
  release: "EVEREST v2, K2SFF v1, Gaia DR4"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "tables of more than 50 K2 papers, including Livingston et al. 2018, Mayo et al. 2018, Dattilo et al. 2019 and Zink et al. 2021", "PhD theses of Hidalgo Soto (2020) and Georgieva (2018)", "Marion Survey", "Planet Hunters Talk", "Gaia DR4 exoplanet candidates", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier report of a transit signal or planet candidate for this star was found. SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star much like the Sun, 840 light-years away, dims by about 0.01% every 7.8 days, as a planet about the size of Earth would make it do.

## Introduction

We searched 20,756 single-campaign K2 light curves of dwarf stars for transits, using the average of two independent reductions. This signal rests on nine transits, and scrambled light curves of the same star produce signals as strong, so about 4 are expected by chance in a search of that size. We therefore measured this star, and two other borderline candidates, again from the pixels.

## Methods

We averaged the EVEREST and K2SFF light curves, removed slow trends, and ran a Box Least Squares search. The new photometry fits the star's variability, the pointing-related noise and the transit in one Gaussian-process model of the pixel data, so no separate correction step can create or weaken a dip. To calibrate it, we measured 282 chance signals in 196 Campaign 4 stars of similar brightness (the strongest signals of their inverted light curves) in the same way, along with injected planets. The pass mark, fewer than 0.1 expected chance signals, was fixed before the star was measured; a first set of 58 comparison stars left the outcome open (0.11), and the set was then enlarged once. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from 2MASS and Gaia DR4, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

The 7.80-day period is the strongest in the averaged light curve, in EVEREST and in K2SFF separately, in the K2SC light curve (Aigrain et al. 2016; PDC version), and in the new photometry.

The new photometry gives 8.5 sigma, 99% of the published strength. Only 3 of the 282 chance signals keep that much, and none of the 86 with a published strength above 6.5 sigma. This lowers the expected number of chance signals in the whole search from about 4 to 0.06.

| Test | Published light curves | New photometry |
|---|---|---|
| Depth, all transits | 94 ± 12 ppm | 122 ± 14 ppm |
| Depth, first / second half | 89 ± 16 / 101 ± 17 ppm | 126 ± 20 / 118 ± 21 ppm |
| Depth, odd / even transits | 89 ± 16 / 100 ± 17 ppm | 95 ± 20 / 147 ± 20 ppm |

The dip is as deep in a 6" aperture (126 ± 20 ppm) as in wider ones (109 ± 11 ppm in 12"), which rules out the known neighbours: the nearest lies 14" away and is ten magnitudes fainter.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it. At G = 11.5 the star is bright enough for one.
