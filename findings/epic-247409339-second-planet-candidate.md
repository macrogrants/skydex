---
id: epic-247409339-second-planet-candidate
name: "EPIC 247409339"
short_description: "A second transit candidate of 1.7 Earth radii (3.07 d) beside a listed 13.83 d candidate (K2)."
claim: "K2 Campaign 13 shows a second transit signal of EPIC 247409339 (TIC 69219280) beside the listed 13.83-day candidate, every 3.0662 days, which makes it a planet candidate of 1.74 ± 0.12 Earth radii."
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
  ra_deg: 75.943054
  dec_deg: 21.4721
  epoch_mjd: null
identifiers:
  - "EPIC 247409339"
  - "TIC 69219280"
  - "Gaia DR3 3409191387112003328"
  - "Gaia DR4 3409191387112003328"
summary_rows:
  - label: Period
    value: "3.0662 ± 0.0006 d"
    dim: "Signal 02"
  - label: Mid-transit
    value: "BJD_TDB 2457861.0022 ± 0.0034"
    dim: "Signal 02"
  - label: Depth
    value: "236 ± 27 ppm"
    dim: "26 transits of 2.3 h"
  - label: Radius
    value: "1.74 ± 0.12 Earth radii"
    dim: "Rp/Rs = 0.0149 ± 0.0009"
  - label: Signal strength
    value: "9.5 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "1390 ± 50 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "6.2 ± 0.4%"
    dim: "TRICERATOPS, 10 runs, no multiplicity correction; eclipsing-binary scenarios 0.02%"
  - label: Host star
    value: "G = 14.36, 5760 K, 1.07 ± 0.04 solar radii, 518 pc"
    dim: "Gaia DR4; RUWE 1.00, no resolved companion, radial velocity 69.8 ± 3.0 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 02 (3.07 d), half-hour averages"
        points: [[-9.75, 5.0, 53.0], [-9.25, 16.4, 46.9], [-8.75, -1.9, 45.0], [-8.25, 63.7, 45.0], [-7.75, 97.6, 45.9], [-7.25, 18.0, 45.0], [-6.75, -26.2, 51.6], [-6.25, -13.0, 49.1], [-5.75, 6.8, 44.1], [-5.25, 30.1, 45.0], [-4.75, -94.3, 45.0], [-4.25, -7.2, 45.9], [-3.75, -1.0, 53.0], [-3.25, 25.6, 48.0], [-2.75, 30.6, 45.0], [-2.25, 40.1, 44.1], [-1.75, -9.5, 44.1], [-1.25, -9.0, 45.0], [-0.75, -205.2, 45.9], [-0.25, -287.2, 48.0], [0.25, -229.9, 45.0], [0.75, -217.8, 45.0], [1.25, 25.3, 44.1], [1.75, 74.9, 48.0], [2.25, -20.2, 51.6], [2.75, -106.0, 45.0], [3.25, -30.9, 42.5], [3.75, -7.6, 44.1], [4.25, -36.7, 45.9], [4.75, -10.0, 48.0], [5.25, 27.5, 49.1], [5.75, -20.6, 45.9], [6.25, -60.2, 45.0], [6.75, -33.6, 45.0], [7.25, -0.2, 45.0], [7.75, -24.5, 48.0], [8.25, -28.5, 53.0], [8.75, 48.2, 45.9], [9.25, 46.2, 45.0], [9.75, 19.8, 44.1]]
reproduce:
  command: "python findings/code/epic-247409339-second-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-247409339-second-planet-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-247409339-second-planet-candidate/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-247409339-second-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-247409339-second-planet-candidate/triceratops_runs.csv
      label: False-positive probabilities, 10 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 13 (MAST)"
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
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "tables of more than 50 K2 papers, including Livingston et al. 2018, Mayo et al. 2018, Dattilo et al. 2019 and Zink et al. 2021", "PhD theses of Hidalgo Soto (2020) and Georgieva (2018)", "Marion Survey", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "Only the 13.83-day signal was found in earlier work (Dattilo et al. 2019; arXiv:2402.07903; one of its dips on Planet Hunters Talk). SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star much like the Sun, 1,700 light-years away, already had one possible planet. The same data show a second one, about 1.7 times as wide as Earth, with an orbit of 3.1 days.

## Introduction

K2 stars with one known transit signal can hide weaker ones. We removed the listed signals from the light curves of 2,544 such stars and searched what was left for further planets.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, cut out the listed transits, and ran a Box Least Squares search. Transit parameters come from MCMC fits with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

Once the 13.83-day transits are removed, 3.066 days is the strongest period in EVEREST (11.4 sigma) and in K2SFF (7.8 sigma) separately. Aperture photometry of the raw pixels (6" radius) shows it at 8 sigma, and wider apertures do not deepen it. In 1,000 versions of this star's light curve with every signal removed and each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 8.2 sigma; the same search gives 9.5 sigma for the new signal. Among 1,096 similarly quiet light curves of other hosts, turned upside down, one false signal is as strong.

| Test | Signal 02 |
|---|---|
| Depth, first / second half | 278 ± 38 / 195 ± 38 ppm |
| Depth, odd / even transits | 265 ± 37 / 203 ± 40 ppm |
| False-positive probability | 6.2 ± 0.4% |

The nearest Gaia star lies 30" away and is 1.1 magnitudes fainter.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it. Stars with several transit candidates host few false positives (Lissauer et al. 2012), and this is not included in the number. The 13.83-day signal comes from the triage tables of Dattilo et al. (2019) and has no Exoplanet Archive entry; its fifth transit is 1,206 ± 122 ppm deep, against 282 to 549 ppm for the others.
