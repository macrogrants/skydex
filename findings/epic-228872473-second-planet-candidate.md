---
id: epic-228872473-second-planet-candidate
name: "EPIC 228872473"
short_description: "A second transit candidate of 2.6 Earth radii (4.40 d) beside a listed 10.58 d candidate (K2)."
claim: "K2 Campaign 10 shows a second transit signal of EPIC 228872473 (TIC 51640851) beside the listed 10.58-day candidate, every 4.3964 days, which makes it a planet candidate of 2.58 ± 0.17 Earth radii."
claim_type: candidate detection
status: candidate
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Mini Neptunes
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
  ra_deg: 189.515545
  dec_deg: -3.742642
  epoch_mjd: null
identifiers:
  - "EPIC 228872473"
  - "TIC 51640851"
  - "Gaia DR3 3681309244991296512"
  - "Gaia DR4 3681309244991296512"
summary_rows:
  - label: Period
    value: "4.3964 ± 0.0007 d"
    dim: "Signal 02"
  - label: Mid-transit
    value: "BJD_TDB 2457623.1813 ± 0.0032"
    dim: "Signal 02"
  - label: Depth
    value: "741 ± 82 ppm"
    dim: "13 transits of 2.8 h"
  - label: Radius
    value: "2.58 ± 0.17 Earth radii"
    dim: "Rp/Rs = 0.0256 ± 0.0013"
  - label: Signal strength
    value: "10.6 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "1070 ± 30 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "2.3 ± 0.3%"
    dim: "TRICERATOPS, 20 runs, no multiplicity correction; eclipsing-binary scenarios 0.03%"
  - label: Host star
    value: "G = 15.42, 5280 K, 0.93 ± 0.04 solar radii, 1005 pc"
    dim: "Gaia DR4; RUWE 1.00, no resolved companion, radial velocity 49.1 ± 4.7 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 02 (4.40 d), half-hour averages"
        points: [[-9.75, 74.8, 151.2], [-9.25, -181.5, 151.2], [-8.75, 190.8, 151.2], [-8.25, 20.7, 157.9], [-7.75, 44.5, 151.2], [-7.25, -10.9, 151.2], [-6.75, 171.7, 145.2], [-6.25, -89.2, 157.9], [-5.75, 216.8, 157.9], [-5.25, 51.4, 145.2], [-4.75, 33.7, 145.2], [-4.25, 182.4, 140.0], [-3.75, -23.3, 151.2], [-3.25, 43.5, 145.2], [-2.75, -102.1, 145.2], [-2.25, -173.2, 145.2], [-1.75, 60.3, 151.2], [-1.25, -288.5, 145.2], [-0.75, -605.6, 151.2], [-0.25, -691.4, 151.2], [0.25, -838.5, 151.2], [0.75, -896.7, 174.6], [1.25, -335.3, 145.2], [1.75, -53.0, 145.2], [2.25, -298.1, 140.0], [2.75, 110.7, 151.2], [3.25, -56.7, 151.2], [3.75, 43.7, 145.2], [4.25, 228.7, 157.9], [4.75, -261.0, 157.9], [5.25, -292.9, 157.9], [5.75, 46.6, 157.9], [6.25, 8.3, 151.2], [6.75, 253.2, 157.9], [7.25, -177.9, 151.2], [7.75, -67.3, 145.2], [8.25, -120.9, 151.2], [8.75, -83.4, 145.2], [9.25, 156.3, 157.9], [9.75, 318.7, 145.2]]
reproduce:
  command: "python findings/code/epic-228872473-second-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-228872473-second-planet-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-228872473-second-planet-candidate/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-228872473-second-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-228872473-second-planet-candidate/triceratops_runs.csv
      label: False-positive probabilities, 20 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 10 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves; transit fits by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Nickolas Oberg, with Claude (Anthropic)"
data:
  survey: "K2"
  release: "EVEREST v2, K2SFF v1, K2SC v2, Gaia DR4"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "tables of more than 50 K2 papers, including Livingston et al. 2018, Mayo et al. 2018, Dattilo et al. 2019 and Zink et al. 2021", "PhD theses of Hidalgo Soto (2020) and Georgieva (2018)", "Marion Survey", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "Only the 10.58-day signal was found in earlier work. SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star slightly smaller and cooler than the Sun, 3,300 light-years away, already had one possible planet. The same data show a second one, about 3 times as wide as Earth, with an orbit of 4.4 days.

## Introduction

K2 stars with one known transit signal can hide weaker ones. We removed the listed signals from the light curves of 2,550 such stars and searched what was left for further planets.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, cut out the listed transits, and ran a Box Least Squares search. Transit parameters come from MCMC fits with a stellar-density prior, the stellar radius from Gaia DR4 photometry, parallax and temperature, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

Once the 10.58-day transits are removed, 4.396 days is the strongest period in EVEREST (12.3 sigma) and in a third reduction, K2SC (11.5 sigma; Aigrain et al. 2016); K2SFF alone gives 7.8 sigma. An aperture of 6" radius on the raw pixels shows it at 10 sigma, which excludes every Gaia star within 40" as its source. In 1,000 versions of this star's light curve with every signal removed and each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 8.5 sigma; the same search gives 10.6 sigma for the new signal. Among 1,083 similarly quiet light curves of other hosts, turned upside down, one false signal is as strong.

| Test | Signal 02 |
|---|---|
| Depth, first / second half | 925 ± 124 / 596 ± 110 ppm |
| Depth, odd / even transits | 765 ± 113 / 714 ± 120 ppm |
| False-positive probability | 2.3 ± 0.3% |

The nearest Gaia star lies 23" away and is 6 magnitudes fainter.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it. Stars with several transit candidates host few false positives (Lissauer et al. 2012), and this is not included in the number. The individual depths scatter slightly more than the noise (chi-squared 17.2 for 12 degrees of freedom).
