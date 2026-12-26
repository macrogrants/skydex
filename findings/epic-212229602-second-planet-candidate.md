---
id: epic-212229602-second-planet-candidate
name: "EPIC 212229602"
short_description: "Withdrawn: this 6.46 d transit candidate was already listed by Hidalgo Soto (2020)."
claim: "K2 Campaign 16 shows a second transit signal of EPIC 212229602 (TIC 117354658) beside the listed 2.941-day candidate, every 6.4619 days, which makes it a planet candidate of 2.05 ± 0.17 Earth radii."
claim_type: candidate detection
status: withdrawn
withdrawn: true
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Super Earths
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
  ra_deg: 131.702929
  dec_deg: 25.368992
  epoch_mjd: null
identifiers:
  - "EPIC 212229602"
  - "TIC 117354658"
  - "Gaia DR3 690835117217529600"
  - "Gaia DR4 690835117217529600"
summary_rows:
  - label: Period
    value: "6.4619 ± 0.0009 d"
    dim: "Signal 02"
  - label: Mid-transit
    value: "BJD_TDB 2458138.7898 ± 0.0024"
    dim: "Signal 02"
  - label: Depth
    value: "779 ± 81 ppm"
    dim: "9 transits of 2.2 h"
  - label: Radius
    value: "2.05 ± 0.17 Earth radii"
    dim: "Rp/Rs = 0.0273 ± 0.0016"
  - label: Signal strength
    value: "13.3 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "740 ± 30 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "7.5 ± 0.9%"
    dim: "TRICERATOPS, 15 runs, no multiplicity correction; eclipsing-binary scenarios 0.01%"
  - label: Host star
    value: "G = 14.18, 4480 K, 0.69 ± 0.04 solar radii, 258 pc"
    dim: "Gaia DR4; RUWE 0.94, no resolved companion, radial velocity -35.7 ± 1.2 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 02 (6.46 d), half-hour averages"
        points: [[-9.75, -69.0, 104.1], [-9.25, 21.1, 104.1], [-8.75, 67.8, 109.2], [-8.25, 98.3, 104.1], [-7.75, -26.1, 115.1], [-7.25, -6.4, 122.1], [-6.75, -3.8, 109.2], [-6.25, -139.6, 104.1], [-5.75, 195.0, 115.1], [-5.25, 144.4, 115.1], [-4.75, -34.7, 109.2], [-4.25, 37.9, 122.1], [-3.75, -111.5, 115.1], [-3.25, 1.5, 130.5], [-2.75, -162.6, 130.5], [-2.25, -46.4, 115.1], [-1.75, 15.3, 122.1], [-1.25, -111.1, 115.1], [-0.75, -805.0, 122.1], [-0.25, -631.5, 115.1], [0.25, -945.4, 130.5], [0.75, -593.1, 115.1], [1.25, -87.9, 109.2], [1.75, 106.9, 104.1], [2.25, -71.5, 104.1], [2.75, 231.8, 115.1], [3.25, -86.9, 109.2], [3.75, 6.7, 109.2], [4.25, 79.6, 109.2], [4.75, -10.9, 122.1], [5.25, 143.6, 104.1], [5.75, 19.5, 104.1], [6.25, 330.6, 109.2], [6.75, -235.0, 115.1], [7.25, -37.7, 109.2], [7.75, -103.9, 122.1], [8.25, 97.7, 140.9], [8.75, -140.9, 109.2], [9.25, -158.4, 130.5], [9.75, -170.6, 122.1]]
reproduce:
  command: "python findings/code/epic-212229602-second-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-212229602-second-planet-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-212229602-second-planet-candidate/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-212229602-second-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-212229602-second-planet-candidate/triceratops_runs.csv
      label: False-positive probabilities, 15 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 16 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves; transit fits by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Diego Hidalgo Soto (2020, PhD thesis, Universidad de La Laguna)"
data:
  survey: "K2"
  release: "EVEREST v2, K2SFF v1, Gaia DR4"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "arXiv source files of 50 K2 papers, including the Campaign 16 and 18 searches, the triage tables of Dattilo et al. 2019 and the ephemeris-matching tables of arXiv:2402.07903", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "Not new: Hidalgo Soto (2020), Table A.1, lists both signals of this star, at 2.941 and 6.462 d."
reported_to: "not yet"
---

## Plain-language summary

A small orange star, 840 light-years away, already had one possible planet. The same data show a second one, about 2 times as wide as Earth, with an orbit of 6.5 days.

## Introduction

K2 stars with one known planet can hide weaker ones. We removed the transits of every listed planet or candidate from the light curves of 485 such stars and searched what was left for further planets.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, cut out the listed transits, and ran a Box Least Squares search. Transit parameters come from MCMC fits with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

Once the 2.941-day transits are removed, 6.46 days is the strongest period in each reduction on its own, with 12.8 sigma in EVEREST and 11.5 sigma in K2SFF. In 1,000 versions of this star's light curve with every signal removed and each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 9.2 sigma; the same search gives 13.3 sigma for the new signal.

| Test | Signal 02 |
|---|---|
| Depth, first / second half | 731 ± 108 / 840 ± 121 ppm |
| Depth, odd / even transits | 800 ± 107 / 752 ± 123 ppm |
| False-positive probability | 7.5 ± 0.9% |

The nearest Gaia star lies 50" away.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it. Stars with several transit candidates host few false positives (Lissauer et al. 2012), and this is not included in the number.

## Corrections

- **2026-12-26:** Withdrawn, not a new detection. The 6.462-day signal is planet c of this star in [Hidalgo Soto (2020)](https://riull.ull.es/xmlui/handle/915/24297), Table A.1. Our first check had missed it.
