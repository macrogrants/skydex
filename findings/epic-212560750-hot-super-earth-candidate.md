---
id: epic-212560750-hot-super-earth-candidate
name: "EPIC 212560750"
short_description: "Transit candidate of 1.4 Earth radii on a 1.65-day orbit around a Sun-like star, seen in two K2 campaigns."
claim: "K2 Campaigns 6 and 17 show a 97 ppm transit signal of EPIC 212560750 (TIC 179017231) every 1.65306 days, which makes it a planet candidate of 1.37 ± 0.07 Earth radii."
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
  ra_deg: 201.777218
  dec_deg: -11.442964
  epoch_mjd: null
identifiers:
  - "EPIC 212560750"
  - "TIC 179017231"
  - "Gaia DR3 3611042308718142208"
  - "Gaia DR4 3611042308718142208"
summary_rows:
  - label: Period
    value: "1.6530589 d"
    dim: "± 0.0000074 d"
  - label: Mid-transit
    value: "BJD_TDB 2457700.5445"
    dim: "± 0.0021 d"
  - label: Depth
    value: "97 ± 8 ppm"
    dim: "85 transits; duration 2.6 h"
  - label: Radius
    value: "1.37 ± 0.07 Earth radii"
    dim: "Rp/Rs = 0.00968 ± 0.00034"
  - label: Signal strength
    value: "12.7 sigma"
    dim: "Campaign 6: 9.6; Campaign 17: 8.3"
  - label: Equilibrium temperature
    value: "1900 ± 50 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "1.5 ± 1.1%"
    dim: "TRICERATOPS, 20 runs, range 0.5 to 4.7%"
  - label: Host star
    value: "G = 13.40, 5890 K, 1.29 ± 0.04 solar radii, 711 pc"
    dim: "Gaia DR4; RUWE 0.96, no resolved companion, radial velocity constant within 1.6 km/s over 28 visits"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "K2 Campaigns 6 and 17, half-hour averages"
        points: [[-7.25, -24.7, 16.9], [-6.75, -1.4, 18.8], [-6.25, -22.1, 16.4], [-5.75, -0.3, 17.2], [-5.25, -5.8, 14.9], [-4.75, 20.1, 15.2], [-4.25, -17.8, 14.5], [-3.75, -10.5, 18.3], [-3.25, -25.0, 13.5], [-2.75, -14.8, 17.7], [-2.25, 1.3, 14.0], [-1.75, -8.2, 16.9], [-1.25, -102.7, 16.8], [-0.75, -111.6, 16.1], [-0.25, -117.4, 19.0], [0.25, -94.6, 16.4], [0.75, -76.5, 19.7], [1.25, 6.2, 18.4], [1.75, -4.0, 16.7], [2.25, 4.4, 16.1], [2.75, -17.7, 14.5], [3.25, 12.7, 14.1], [3.75, -9.4, 16.8], [4.25, -28.3, 14.3], [4.75, 11.2, 15.4], [5.25, -1.1, 14.9], [5.75, -28.5, 19.4], [6.25, 26.2, 16.7], [6.75, 27.2, 16.6], [7.25, 18.0, 17.2]]
reproduce:
  command: "python findings/code/epic-212560750-hot-super-earth-candidate/check_signal.py"
  files:
    - path: findings/code/epic-212560750-hot-super-earth-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-212560750-hot-super-earth-candidate/folded_light_curve.csv
      label: Folded light curve
    - path: findings/code/epic-212560750-hot-super-earth-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-212560750-hot-super-earth-candidate/triceratops_runs.csv
      label: False-positive probability, 20 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaigns 6 and 17 (MAST)"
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
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP", "VizieR planet and K2 catalogues", "VSX", "arXiv full text of the main K2 catalogue papers", "OpenAlex", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier report of a transit signal or planet candidate for this star was found. SIMBAD was offline."
reported_to: "not yet"
---

## Plain-language summary

A Sun-like star 2,300 light-years away dims by 0.01% every 40 hours, as a planet about a third wider than Earth would make it do. It orbits so close that its surface would be hot enough to melt rock.

## Introduction

Most K2 planet searches treated each 80-day campaign separately. We searched about 14,300 stars that were observed in two or more campaigns, using all their data together, which reaches shallower transits.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, and searched all campaigns of each star jointly with a statistic that includes correlated noise. The same search on light curves with scrambled segments sets the false-alarm level: among all stars, the strongest chance signal with 20 or more transits reached 9.0 sigma. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

The signal reaches 12.7 sigma jointly and is the strongest in each campaign alone (9.6 and 8.3 sigma). A Box Least Squares search with different detrending recovers the same period in both reductions and both campaigns.

| Test | Result |
|---|---|
| Depth, Campaign 6 / 17 (EVEREST) | 96 ± 9 / 97 ± 12 ppm |
| Odd / even transits | 89 ± 13 / 82 ± 13 ppm |
| Source of the dip | target preferred over the neighbour 16.5" away by Δχ² = 65 |
| False-positive probability | 1.5 ± 1.1%; nearby stars 0.05% |

## Discussion

The false-positive probability lies at the usual 1.5% validation threshold, so we call this a candidate and not a validated planet. Nearly all of it is the chance that the planet orbits an unresolved companion star, in which case it would be larger than stated; eclipsing binaries account for at most 0.2%. We know of no high-resolution image of the star; one would test this directly.
