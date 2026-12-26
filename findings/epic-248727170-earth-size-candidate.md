---
id: epic-248727170-earth-size-candidate
name: "EPIC 248727170"
short_description: "Transit candidate of 1.1 Earth radii on a 4.30-day orbit around an orange dwarf, from K2 Campaign 14."
claim: "K2 Campaign 14 shows a 206 ppm transit signal of EPIC 248727170 (TIC 393545080) every 4.2952 days, which makes it a planet candidate of 1.14 ± 0.08 Earth radii."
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
  ra_deg: 161.043281
  dec_deg: 8.958788
  epoch_mjd: null
identifiers:
  - "EPIC 248727170"
  - "TIC 393545080"
  - "Gaia DR3 3868873249946438144"
  - "Gaia DR4 3868873249946438144"
summary_rows:
  - label: Period
    value: "4.29521 ± 0.00107 d"
    dim: "K2 Campaign 14"
  - label: Mid-transit
    value: "BJD_TDB 2457946.4462 ± 0.0065"
    dim: "Reference epoch of the fit"
  - label: Depth
    value: "206 ± 25 ppm"
    dim: "19 transits of 2.5 h"
  - label: Radius
    value: "1.14 ± 0.08 Earth radii"
    dim: "Rp/Rs = 0.0137 ± 0.0008"
  - label: Signal strength
    value: "9.6 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF"
  - label: Equilibrium temperature
    value: "970 ± 40 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "8.0 ± 0.5%"
    dim: "TRICERATOPS, 20 runs; eclipsing-binary scenarios 0.06%"
  - label: Host star
    value: "G = 14.14, 4930 K, 0.77 ± 0.03 solar radii, 412 pc"
    dim: "Gaia DR4 and 2MASS; RUWE 0.93, no resolved companion, radial velocity 0.5 ± 1.6 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "K2 Campaign 14, half-hour averages"
        points: [[-9.75, -15.3, 44.0], [-9.25, -26.2, 42.8], [-8.75, -59.5, 46.7], [-8.25, -49.1, 46.7], [-7.75, 1.7, 48.2], [-7.25, -37.6, 45.3], [-6.75, -83.7, 42.8], [-6.25, -46.8, 44.0], [-5.75, -93.8, 49.9], [-5.25, 1.6, 49.9], [-4.75, 21.6, 46.7], [-4.25, 58.5, 42.8], [-3.75, -18.7, 44.0], [-3.25, -5.0, 44.0], [-2.75, 16.8, 46.7], [-2.25, -27.7, 44.0], [-1.75, -8.1, 44.0], [-1.25, -106.3, 42.8], [-0.75, -168.7, 44.0], [-0.25, -244.4, 44.0], [0.25, -225.3, 48.2], [0.75, -174.9, 46.7], [1.25, -163.2, 45.3], [1.75, -35.7, 46.7], [2.25, 50.3, 45.3], [2.75, 16.5, 45.3], [3.25, 84.8, 45.3], [3.75, 48.6, 42.8], [4.25, -42.0, 44.0], [4.75, 0.8, 44.0], [5.25, -17.3, 45.3], [5.75, 17.5, 44.0], [6.25, -14.7, 48.2], [6.75, 82.6, 45.3], [7.25, -9.3, 46.7], [7.75, -14.1, 46.7], [8.25, -92.4, 46.7], [8.75, 0.3, 45.3], [9.25, -13.0, 48.2], [9.75, -35.9, 46.7]]
reproduce:
  command: "python findings/code/epic-248727170-earth-size-candidate/check_signal.py"
  files:
    - path: findings/code/epic-248727170-earth-size-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-248727170-earth-size-candidate/folded_light_curve.csv
      label: Folded light curve
    - path: findings/code/epic-248727170-earth-size-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-248727170-earth-size-candidate/triceratops_runs.csv
      label: False-positive probability, 20 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves of Campaign 14 (MAST)"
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

An orange dwarf star 1,300 light-years away dims by about 0.02% every 4.3 days, as a planet slightly wider than Earth would make it do.

## Introduction

Small planets leave weak signals in single 80-day K2 campaigns, where they are hard to tell from instrumental noise in one reduction alone. We searched the average of two independent reductions for 20,756 light curves of dwarf stars, and kept signals present in both reductions and in both halves of the campaign.

## Methods

We averaged the EVEREST and K2SFF light curves, removed trends longer than about a day, and ran a Box Least Squares search. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from 2MASS and Gaia DR4, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

The 4.295-day period is the strongest in the averaged light curve and in EVEREST and K2SFF separately. Aperture photometry of the raw pixels (6" radius) shows the signal at 9.7 sigma, and wider apertures do not deepen it. In 1,000 versions of this light curve with each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 7.4 sigma; the same search gives 9.6 sigma for the real curve. Among the 20,638 scrambled light curves of the whole survey, no chance signal with 15 to 30 transits is as strong.

| Test | Result |
|---|---|
| Depth, first / second half | 205 ± 35 / 208 ± 36 ppm |
| Depth, odd / even transits | 199 ± 35 / 214 ± 36 ppm |
| False-positive probability | 8.0 ± 0.5%; nearby stars below 0.001% |

Gaia DR4 lists one other star within 45", 25" away and 6.8 magnitudes fainter.

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it.
