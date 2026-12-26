---
id: epic-211506851-two-more-planet-candidates
name: "EPIC 211506851"
short_description: "Withdrawn: these 3.39 and 6.86 d transit candidates were already listed by Hidalgo Soto (2020)."
claim: "K2 Campaign 18 shows two transit signals of EPIC 211506851 (TIC 21245633) beside the listed 10.54-day candidate, every 3.3876 and 6.8587 days, which makes them planet candidates of 1.34 ± 0.09 and 1.48 ± 0.10 Earth radii."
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
  ra_deg: 129.255773
  dec_deg: 13.236006
  epoch_mjd: null
identifiers:
  - "EPIC 211506851"
  - "TIC 21245633"
  - "Gaia DR3 603248192747218560"
  - "Gaia DR4 603248192747218560"
summary_rows:
  - label: Period
    value: "3.3876 ± 0.0007; 6.8587 ± 0.0022 d"
    dim: "Signals 02 and 03"
  - label: Mid-transit
    value: "BJD_TDB 2458276.5811 ± 0.0029; 2458275.3457 ± 0.0035"
    dim: "Signals 02 and 03"
  - label: Depth
    value: "219 ± 22 ppm; 222 ± 26 ppm"
    dim: "14 transits of 2.5 h; 7 transits of 3.1 h"
  - label: Radius
    value: "1.34 ± 0.09; 1.48 ± 0.10 Earth radii"
    dim: "Rp/Rs = 0.0133 ± 0.0007; 0.0148 ± 0.0008"
  - label: Signal strength
    value: "9.3 sigma; 9.2 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "1240 ± 40 K; 980 ± 30 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "4.8 ± 0.4%; 5.9 ± 0.4%"
    dim: "TRICERATOPS, 15 runs each, no multiplicity correction; eclipsing-binary scenarios 0.01%"
  - label: Host star
    value: "G = 13.13, 5540 K, 0.92 ± 0.04 solar radii, 396 pc"
    dim: "Gaia DR4; RUWE 1.01, no resolved companion, radial velocity -1.6 ± 1.1 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 02 (3.39 d), half-hour averages"
        points: [[-9.75, -58.8, 39.4], [-9.25, 59.7, 39.4], [-8.75, -26.9, 42.8], [-8.25, -12.2, 39.4], [-7.75, -10.9, 39.4], [-7.25, 19.7, 42.8], [-6.75, 18.9, 36.7], [-6.25, -9.4, 39.4], [-5.75, 26.6, 38.0], [-5.25, 40.2, 41.0], [-4.75, 60.9, 41.0], [-4.25, -21.4, 39.4], [-3.75, 55.8, 38.0], [-3.25, -16.2, 41.0], [-2.75, 10.4, 39.4], [-2.25, -13.3, 41.0], [-1.75, 36.8, 36.7], [-1.25, -91.3, 39.4], [-0.75, -195.1, 41.0], [-0.25, -208.4, 39.4], [0.25, -135.1, 44.9], [0.75, -225.1, 39.4], [1.25, -60.7, 39.4], [1.75, 25.0, 38.0], [2.25, 29.3, 41.0], [2.75, 26.3, 38.0], [3.25, -5.7, 35.5], [3.75, 74.2, 38.0], [4.25, 6.7, 39.4], [4.75, -7.3, 41.0], [5.25, 32.8, 41.0], [5.75, 13.1, 41.0], [6.25, 42.0, 38.0], [6.75, 15.4, 38.0], [7.25, 35.0, 38.0], [7.75, -14.4, 39.4], [8.25, 14.1, 34.5], [8.75, 26.2, 39.4], [9.25, 12.1, 42.8], [9.75, -116.6, 39.4]]
      - label: "Signal 03 (6.86 d), half-hour averages"
        points: [[-9.75, 85.3, 53.7], [-9.25, -52.8, 53.7], [-8.75, -23.5, 53.7], [-8.25, 34.5, 63.5], [-7.75, -61.9, 82.0], [-7.25, 57.9, 58.0], [-6.75, -63.7, 53.7], [-6.25, 39.6, 53.7], [-5.75, 64.5, 53.7], [-5.25, 27.6, 53.7], [-4.75, -71.0, 58.0], [-4.25, 73.4, 53.7], [-3.75, 15.4, 50.2], [-3.25, -1.8, 53.7], [-2.75, -9.4, 53.7], [-2.25, -104.9, 53.7], [-1.75, 51.6, 53.7], [-1.25, -203.1, 53.7], [-0.75, -223.0, 58.0], [-0.25, -302.3, 53.7], [0.25, -177.7, 53.7], [0.75, -255.5, 53.7], [1.25, -167.1, 53.7], [1.75, 58.1, 63.5], [2.25, -81.9, 53.7], [2.75, -19.1, 50.2], [3.25, -64.1, 58.0], [3.75, -105.5, 58.0], [4.25, 6.4, 53.7], [4.75, -30.5, 63.5], [5.25, -9.5, 58.0], [5.75, -105.9, 53.7], [6.25, -41.9, 58.0], [6.75, -1.9, 58.0], [7.25, 7.9, 53.7], [7.75, -60.4, 58.0], [8.25, -16.6, 53.7], [8.75, -62.9, 53.7], [9.25, -54.2, 53.7], [9.75, -11.5, 63.5]]
reproduce:
  command: "python findings/code/epic-211506851-two-more-planet-candidates/check_signal.py"
  files:
    - path: findings/code/epic-211506851-two-more-planet-candidates/check_signal.py
      label: Recovers the signals from the public light curves
    - path: findings/code/epic-211506851-two-more-planet-candidates/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-211506851-two-more-planet-candidates/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-211506851-two-more-planet-candidates/triceratops_runs.csv
      label: False-positive probabilities, 15 runs per signal
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 18 (MAST)"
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
  result: "Not new: Hidalgo Soto (2020), Table A.1, lists all three signals of this star, at 3.387, 6.858 and 10.541 d."
reported_to: "not yet"
---

## Plain-language summary

A star much like the Sun, 1,300 light-years away, already had one possible planet. The same data show two smaller, faster ones, about 1.3 and 1.5 times as wide as Earth, with orbits of 3.4 and 6.9 days.

## Introduction

K2 stars with one known planet can hide weaker ones. We removed the transits of every listed planet or candidate from the light curves of 485 such stars and searched what was left for further planets.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, cut out the listed transits, and ran a Box Least Squares search. Transit parameters come from MCMC fits with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probabilities from TRICERATOPS (Giacalone et al. 2021).

## Results

Once the 10.54-day transits are removed, each reduction on its own shows both new signals, with 11.2 and 12.9 sigma in EVEREST and 8.5 and 7.4 sigma in K2SFF for signals 02 and 03. In 1,000 versions of this star's light curve with every signal removed and each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 8.0 sigma; the same search gives 9.3 and 9.2 sigma for the two signals.

| Test | Signal 02 | Signal 03 |
|---|---|---|
| Depth, first / second half | 199 ± 30 / 241 ± 32 ppm | 209 ± 34 / 241 ± 41 ppm |
| Depth, odd / even transits | 197 ± 33 / 236 ± 29 ppm | 230 ± 35 / 212 ± 40 ppm |
| False-positive probability | 4.8 ± 0.4% | 5.9 ± 0.4% |

The nearest Gaia star lies 30" away and is 7 magnitudes fainter.

## Discussion

The false-positive probabilities lie above the usual 1.5% validation threshold. Nearly all of this is the chance that the planets orbit an unresolved companion star, which would make them larger; a high-resolution image would settle it. Stars with several transit candidates host few false positives (Lissauer et al. 2012), and this is not included in the numbers. The periods lie just outside the 2:1 and 3:2 resonances (ratios 2.02 and 1.54).

## Corrections

- **2026-12-26:** Withdrawn, not a new detection. The 3.387- and 6.858-day signals are planets b and c of this star in [Hidalgo Soto (2020)](https://riull.ull.es/xmlui/handle/915/24297), Table A.1. Our first check had missed it.
