---
id: epic-212660162-two-planet-candidates
name: "EPIC 212660162"
short_description: "Two transit candidates of 2.1 and 1.5 Earth radii, periods 23.0 and 5.03 days, around a G = 11.9 star (K2)."
claim: "K2 Campaigns 6 and 17 show two transit signals of EPIC 212660162 (TIC 2536842), every 22.9793 and 5.02585 days, which makes them planet candidates of 2.12 ± 0.12 and 1.45 ± 0.07 Earth radii."
claim_type: candidate detection
status: candidate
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
  ra_deg: 207.876251
  dec_deg: -9.209447
  epoch_mjd: null
identifiers:
  - "EPIC 212660162"
  - "TIC 2536842"
  - "Gaia DR3 3618667967317626624"
  - "Gaia DR4 3618667967317626624"
summary_rows:
  - label: Period
    value: "22.97933 ± 0.00032 d; 5.025848 ± 0.000045 d"
    dim: "Signals 01 and 02"
  - label: Mid-transit
    value: "BJD_TDB 2457758.2969 ± 0.0043; 2457713.5753 ± 0.0042"
    dim: "Signals 01 and 02"
  - label: Depth
    value: "152 ± 14 ppm; 70 ± 8 ppm"
    dim: "6 transits of 6.3 h; 28 transits of 4.6 h"
  - label: Radius
    value: "2.12 ± 0.12; 1.45 ± 0.07 Earth radii"
    dim: "Rp/Rs = 0.0127 ± 0.0006; 0.0087 ± 0.0003"
  - label: Signal strength
    value: "9.3 sigma; 9.6 sigma"
    dim: "Campaign 6: 7.6, 7.3; Campaign 17: 5.5, 6.2"
  - label: Equilibrium temperature
    value: "840 ± 30 K; 1430 ± 30 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "0.73 ± 0.19%; 0.24 ± 0.09%"
    dim: "TRICERATOPS, 20 runs each, no multiplicity correction; eclipsing-binary scenarios 0.07% or less"
  - label: Host star
    value: "G = 11.91, 5770 K, 1.53 ± 0.05 solar radii, 400 pc"
    dim: "Gaia DR4; RUWE 1.04, no resolved companion; radial velocity 33.0 ± 0.1 km/s (GALAH, 2015) and 32.3 ± 0.5 km/s (Gaia DR4 mean)"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 01 (22.98 d), one-hour averages"
        points: [[-11.50, -25.4, 26.7], [-10.50, 20.9, 25.5], [-9.50, 22.2, 39.2], [-8.50, 28.0, 27.7], [-7.50, -59.4, 24.6], [-6.50, -33.7, 22.0], [-5.50, 58.8, 30.1], [-4.50, -18.0, 14.5], [-3.50, -9.1, 28.5], [-2.50, -162.9, 24.2], [-1.50, -145.4, 18.4], [-0.50, -168.3, 46.0], [0.50, -158.2, 37.3], [1.50, -159.4, 37.2], [2.50, -125.1, 26.6], [3.50, -39.3, 33.6], [4.50, -31.7, 29.3], [5.50, 9.8, 22.1], [6.50, -56.0, 30.2], [7.50, -26.1, 25.9], [8.50, -11.7, 26.3], [9.50, -24.6, 24.2], [10.50, 46.4, 24.6], [11.50, 32.6, 26.4]]
      - label: "Signal 02 (5.03 d), half-hour averages"
        points: [[-11.75, -18.2, 14.3], [-11.25, 7.6, 18.4], [-10.75, 6.2, 21.9], [-10.25, -1.2, 14.1], [-9.75, -23.3, 18.4], [-9.25, -39.7, 14.6], [-8.75, -35.9, 16.3], [-8.25, -12.7, 24.5], [-7.75, -22.8, 18.1], [-7.25, -16.1, 16.5], [-6.75, -34.8, 14.7], [-6.25, -19.6, 20.2], [-5.75, 8.7, 14.4], [-5.25, -20.2, 21.0], [-4.75, -3.6, 16.9], [-4.25, -10.0, 17.3], [-3.75, 3.3, 15.1], [-3.25, 29.2, 19.1], [-2.75, 0.6, 19.4], [-2.25, -36.4, 16.7], [-1.75, -89.2, 17.2], [-1.25, -77.2, 21.6], [-0.75, -87.8, 19.5], [-0.25, -60.0, 15.8], [0.25, -67.3, 18.6], [0.75, -92.4, 13.8], [1.25, -67.1, 25.1], [1.75, -72.4, 18.6], [2.25, -20.4, 14.2], [2.75, -3.7, 18.3], [3.25, -22.6, 12.7], [3.75, -12.1, 16.3], [4.25, 37.6, 22.8], [4.75, -19.8, 16.8], [5.25, -6.2, 12.2], [5.75, 21.7, 12.6], [6.25, -21.9, 18.1], [6.75, -8.8, 25.1], [7.25, 11.5, 17.7], [7.75, -16.4, 15.4], [8.25, 30.3, 15.7], [8.75, 3.3, 18.0], [9.25, -8.5, 22.9], [9.75, -19.1, 25.7], [10.25, 12.3, 14.5], [10.75, 3.8, 18.8], [11.25, 15.6, 18.5], [11.75, -4.6, 16.2]]
reproduce:
  command: "python findings/code/epic-212660162-two-planet-candidates/check_signal.py"
  files:
    - path: findings/code/epic-212660162-two-planet-candidates/check_signal.py
      label: Recovers both signals from the public light curves
    - path: findings/code/epic-212660162-two-planet-candidates/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-212660162-two-planet-candidates/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-212660162-two-planet-candidates/triceratops_runs.csv
      label: False-positive probabilities, 20 runs per signal
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaigns 6 and 17 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves; transit fits by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Nickolas Oberg, with Claude (Anthropic)"
data:
  survey: "K2"
  release: "EVEREST v2, K2SFF v1, Gaia DR4"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "VizieR (all tables at this position)", "arXiv source files of 50 K2 papers, including the triage tables of Dattilo et al. 2019 and the ephemeris-matching tables of arXiv:2402.07903", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier report of a transit signal or planet candidate for this star was found. SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star slightly larger than the Sun, 1,300 light-years away, dims by a tiny amount every 5 days and by a little more every 23 days. Two planets, one about 1.5 and one about 2.1 times as wide as Earth, would explain both.

## Introduction

Most K2 planet searches treated each 80-day campaign separately. We searched about 14,300 stars that were observed in two or more campaigns, using all their data together, which reaches shallower transits.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, and searched all campaigns of each star jointly with a statistic that includes correlated noise. The same search and checks on light curves with scrambled or inverted segments set the false-alarm level. Transit parameters come from MCMC fits with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probabilities from TRICERATOPS (Giacalone et al. 2021).

## Results

Both signals exceed the strongest chance signal among all stars with a similar number of transits: 9.3 against 8.2 sigma for signal 01, 9.6 against 7.8 sigma for signal 02. With both signals removed and Campaign 17 shifted in time against Campaign 6 by 200 random amounts, the strongest false signal in this star's own light curve reaches 6.7 sigma. A Box Least Squares search of both campaigns finds 22.98 days first and, with those transits removed, 5.03 days.

| Test | Signal 01 | Signal 02 |
|---|---|---|
| Depth, Campaign 6 / 17 | 157 ± 19 / 146 ± 21 ppm | 71 ± 10 / 69 ± 12 ppm |
| Odd / even transits | 124 ± 17 / 212 ± 25 ppm | 76 ± 11 / 66 ± 10 ppm |
| Weakest result without any one transit | 7.8 sigma | 8.8 sigma |
| False-positive probability | 0.73 ± 0.19% | 0.24 ± 0.09% |

No Gaia star within 25" of the target is bright enough to cause either signal.

## Discussion

Both false-positive probabilities lie below the usual 1.5% validation threshold. We still call the signals candidates, because we know of no high-resolution image that excludes a close companion; the radial velocities from GALAH and Gaia agree and show no sign of one. The odd and even transits of signal 01 differ by 2.9 sigma with only six transits (2.2 sigma if correlated noise is included); a new observation of that transit would settle this.
