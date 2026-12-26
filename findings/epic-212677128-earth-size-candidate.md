---
id: epic-212677128-earth-size-candidate
name: "EPIC 212677128"
short_description: "Transit candidate of 1.1 Earth radii on a 1.05-day orbit around a Sun-like star, from K2 Campaign 6."
claim: "K2 Campaign 6 shows a 121 ppm transit signal of EPIC 212677128 (TIC 179011405) every 1.0488 days, which makes it a planet candidate of 1.14 ± 0.09 Earth radii."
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
  ra_deg: 201.459251
  dec_deg: -8.810875
  epoch_mjd: null
identifiers:
  - "EPIC 212677128"
  - "TIC 179011405"
  - "Gaia DR3 3624199374093791616"
  - "Gaia DR4 3624199374093791616"
summary_rows:
  - label: Period
    value: "1.04882 ± 0.00013 d"
    dim: "K2 Campaign 6"
  - label: Mid-transit
    value: "BJD_TDB 2457256.3900 ± 0.0027"
    dim: "Reference epoch of the fit"
  - label: Depth
    value: "121 ± 14 ppm"
    dim: "64 transits of 1.6 h"
  - label: Radius
    value: "1.14 ± 0.09 Earth radii"
    dim: "Rp/Rs = 0.0099 ± 0.0008"
  - label: Signal strength
    value: "8.7 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "1980 ± 70 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "9.3 ± 0.4%"
    dim: "TRICERATOPS, 15 runs; eclipsing-binary scenarios 0.01%"
  - label: Host star
    value: "G = 13.85, 5750 K, 1.05 ± 0.04 solar radii, 691 pc"
    dim: "Gaia DR4 and 2MASS; RUWE 1.01, no resolved companion, radial velocity 14.6 ± 1.5 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "K2 Campaign 6, half-hour averages"
        points: [[-9.75, -1.7, 19.8], [-9.25, 38.3, 19.4], [-8.75, 18.2, 20.0], [-8.25, 8.3, 19.4], [-7.75, 15.6, 20.4], [-7.25, 36.6, 20.1], [-6.75, -22.6, 19.7], [-6.25, 18.9, 20.1], [-5.75, 1.0, 19.1], [-5.25, -6.8, 20.1], [-4.75, 4.4, 20.3], [-4.25, 2.5, 20.6], [-3.75, 20.3, 19.7], [-3.25, 10.7, 20.6], [-2.75, 9.9, 19.8], [-2.25, -16.6, 19.5], [-1.75, 19.3, 19.7], [-1.25, -8.7, 20.0], [-0.75, -51.9, 19.4], [-0.25, -92.2, 20.3], [0.25, -117.7, 19.7], [0.75, -68.4, 20.1], [1.25, 23.2, 20.0], [1.75, 20.0, 19.7], [2.25, -4.6, 19.7], [2.75, -0.5, 20.0], [3.25, -23.8, 19.7], [3.75, 5.4, 20.1], [4.25, 1.9, 20.3], [4.75, -24.3, 19.5], [5.25, -1.4, 19.8], [5.75, 5.8, 20.1], [6.25, -28.7, 19.7], [6.75, 12.2, 19.5], [7.25, -8.5, 20.3], [7.75, -28.3, 20.0], [8.25, -26.5, 20.0], [8.75, 18.0, 19.5], [9.25, -60.2, 20.9], [9.75, 7.5, 19.7]]
reproduce:
  command: "python findings/code/epic-212677128-earth-size-candidate/check_signal.py"
  files:
    - path: findings/code/epic-212677128-earth-size-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-212677128-earth-size-candidate/folded_light_curve.csv
      label: Folded light curve
    - path: findings/code/epic-212677128-earth-size-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-212677128-earth-size-candidate/triceratops_runs.csv
      label: False-positive probability, 15 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 6 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves; transit fit by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Nickolas Oberg, with Claude (Anthropic)"
data:
  survey: "K2"
  release: "EVEREST v2, K2SFF v1, Gaia DR4"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "tables of more than 50 K2 papers, including Livingston et al. 2018, Mayo et al. 2018, Dattilo et al. 2019 and Zink et al. 2021", "PhD theses of Hidalgo Soto (2020) and Georgieva (2018)", "Marion Survey", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier report of a transit signal or planet candidate for this star was found. SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star much like the Sun 2,300 light-years away dims by about 0.01% every 25 hours, as a planet slightly wider than Earth would make it do.

## Introduction

Small planets leave weak signals in single 80-day K2 campaigns, where they are hard to tell from instrumental noise in one reduction alone. We searched the average of two independent reductions for 20,756 light curves of dwarf stars, and kept signals present in both reductions and in both halves of the campaign.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, and ran a Box Least Squares search. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from 2MASS and Gaia DR4, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

Among periods above 0.6 days, 1.049 days is the strongest in the averaged light curve, in EVEREST and in K2SFF separately; it is also the strongest in the independent K2SC light curve (Aigrain et al. 2016; PDC version). Aperture photometry of the raw pixels (8" radius) shows the signal at 8.3 sigma. In 1,000 versions of this light curve with each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 6.7 sigma; the same search gives 8.7 sigma for the real curve.

| Test | Result |
|---|---|
| Depth, first / second half | 133 ± 20 / 107 ± 22 ppm |
| Depth, odd / even transits | 145 ± 20 / 94 ± 21 ppm |
| False-positive probability | 9.3 ± 0.4%; nearby stars below 0.001% |

A source 4.3 magnitudes fainter in the Kepler band (EPIC 212677160) lies 13.7" away. The signal is as deep in a 6" aperture, which excludes most of its light, as in wider ones.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it.
