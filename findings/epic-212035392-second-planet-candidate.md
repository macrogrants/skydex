---
id: epic-212035392-second-planet-candidate
name: "EPIC 212035392"
short_description: "A second transit candidate of 2.1 Earth radii (6.91 d) on a K dwarf that was never a K2 target."
claim: "Three K2 campaigns show a second transit signal of EPIC 212035392 (TIC 178268710), every 6.9136 days, which makes it a planet candidate of 2.06 ± 0.12 Earth radii."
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
  ra_deg: 128.13905
  dec_deg: 20.843908
  epoch_mjd: null
identifiers:
  - "EPIC 212035392"
  - "TIC 178268710"
  - "Gaia DR3 664658700297861248"
summary_rows:
  - label: Period
    value: "6.91361 ± 0.00003 d"
    dim: "Signal 02"
  - label: Mid-transit
    value: "BJD_TDB 2457821.6083 ± 0.0019"
    dim: "Signal 02"
  - label: Depth
    value: "763 ± 60 ppm"
    dim: "27 transits of 2.0 h"
  - label: Radius
    value: "2.06 ± 0.12 Earth radii"
    dim: "Rp/Rs = 0.0274 ± 0.0014"
  - label: Signal strength
    value: "13.6 sigma"
    dim: "Three campaigns folded together, average of two reductions"
  - label: Equilibrium temperature
    value: "710 ± 30 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "10.2 ± 1.1%"
    dim: "TRICERATOPS, 21 runs, no multiplicity correction; eclipsing-binary scenarios 0.01%"
  - label: Host star
    value: "G = 14.92, 4430 K, 0.69 ± 0.02 solar radii, 377 pc"
    dim: "Gaia DR3 and 2MASS; RUWE 1.03, no resolved companion"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "Signal 02 (6.91 d), half-hour averages"
        points: [[-9.75, -0.2, 90.4], [-9.25, 152.9, 89.5], [-8.75, 51.7, 91.6], [-8.25, -37.4, 96.4], [-7.75, 18.9, 91.6], [-7.25, -25.1, 87.5], [-6.75, 128.0, 90.7], [-6.25, 9.4, 84.3], [-5.75, 71.7, 89.5], [-5.25, 155.8, 92.9], [-4.75, 123.7, 87.2], [-4.25, 103.6, 87.2], [-3.75, -55.4, 88.3], [-3.25, 87.6, 86.7], [-2.75, 90.9, 90.4], [-2.25, -60.1, 100.7], [-1.75, 44.8, 92.9], [-1.25, 93.4, 92.9], [-0.75, -464.1, 89.4], [-0.25, -692.1, 92.5], [0.25, -806.4, 92.9], [0.75, -596.5, 88.3], [1.25, 27.2, 92.6], [1.75, 124.6, 89.1], [2.25, 56.7, 91.6], [2.75, -25.7, 91.6], [3.25, -104.6, 89.5], [3.75, 102.5, 92.6], [4.25, 25.6, 86.4], [4.75, 153.1, 89.5], [5.25, 75.9, 86.4], [5.75, -132.0, 90.6], [6.25, 182.8, 91.6], [6.75, -130.0, 93.9], [7.25, 88.2, 86.4], [7.75, 104.7, 88.3], [8.25, -139.9, 88.3], [8.75, 185.0, 87.5], [9.25, 27.8, 93.8], [9.75, -113.4, 89.5]]
      - label: "Signal 01 (2.71 d), half-hour averages"
        points: [[-9.75, -4.7, 56.9], [-9.25, 21.4, 57.2], [-8.75, 44.9, 57.9], [-8.25, 25.6, 55.3], [-7.75, -27.0, 56.9], [-7.25, 102.6, 55.1], [-6.75, 100.6, 55.9], [-6.25, 3.5, 56.4], [-5.75, -67.9, 56.4], [-5.25, 71.6, 56.7], [-4.75, 39.4, 57.5], [-4.25, 88.8, 58.2], [-3.75, 42.8, 55.8], [-3.25, 83.2, 56.7], [-2.75, 15.0, 57.5], [-2.25, 153.3, 58.6], [-1.75, 104.9, 56.6], [-1.25, -6.7, 56.4], [-0.75, -442.6, 56.9], [-0.25, -1018.4, 57.9], [0.25, -968.4, 54.7], [0.75, -468.2, 58.8], [1.25, 10.0, 57.7], [1.75, 68.6, 57.2], [2.25, 106.7, 59.0], [2.75, 98.8, 60.3], [3.25, -41.3, 59.1], [3.75, 4.5, 56.1], [4.25, -41.8, 56.6], [4.75, -51.1, 55.1], [5.25, 63.1, 57.7], [5.75, 80.2, 57.1], [6.25, -14.6, 58.5], [6.75, 16.1, 59.4], [7.25, 30.6, 57.7], [7.75, 21.8, 58.3], [8.25, -65.9, 57.4], [8.75, -8.1, 58.3], [9.25, 34.1, 56.4], [9.75, 12.3, 58.0]]
reproduce:
  command: "python findings/code/epic-212035392-second-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-212035392-second-planet-candidate/check_signal.py
      label: Recovers both signals from the public pixel files
    - path: findings/code/epic-212035392-second-planet-candidate/folded_light_curves.csv
      label: Folded light curves
    - path: findings/code/epic-212035392-second-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-212035392-second-planet-candidate/triceratops_runs.csv
      label: False-positive probabilities, 21 runs
  repo: null
  data_inputs: "K2 target pixel files of EPIC 212035441, Campaigns 5, 16 and 18 (MAST)"
credit:
  observed_by: "NASA Kepler/K2"
  measured_by: "Light curves extracted from K2 pixel files and transit fits by Nickolas Oberg with Claude (Anthropic)"
  found_by: "Nickolas Oberg, with Claude (Anthropic)"
data:
  survey: "K2"
  release: "K2 target pixel files, Gaia DR3, 2MASS"
  usage_rules: "Public data from the Mikulski Archive for Space Telescopes (MAST)."
known_check:
  date: "2026-12-26"
  sources: ["NASA Exoplanet Archive K2 table (copy of 25 December 2026)", "ADS full-text search", "ExoFOP", "tables of more than 50 K2 papers, including Zink et al. 2021", "Marion Survey", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier planet claim at 6.91 days. The code of the Marion Survey records the dip on this star, while rejecting it as a planet of the red dwarf EPIC 212035441. SIMBAD could not be reached."
reported_to: "not yet"
---

## Plain-language summary

An orange dwarf star 1,200 light-years away was never chosen for study by the Kepler telescope, but it sits at the edge of the images of a neighbouring star. Those images show a possible planet about twice as wide as Earth, with an orbit of 6.9 days, next to one already suspected at 2.7 days.

## Introduction

K2 light curves were made for the selected targets, but their pixel files hold other stars as well. We extracted and searched the light curves of dwarf stars that were never targets themselves.

## Methods

Each star was measured with pixel-level decorrelation (as in EVEREST) and with a correction against telescope pointing (as in K2SFF), and the two were averaged. We cut out the 2.7145-day transits and ran a Box Least Squares search. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from the K-band relation of Mann et al. (2015), and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

Once the 2.7145-day transits are removed, 6.91 days is the strongest period above one day in each of the three campaigns separately (9.4, 7.2 and 9.9 sigma), and one linear ephemeris fits all three, which span three years. In 1,000 versions of the light curve with each 7-day block shifted by a random time, the strongest false signal with six or more transits reaches 10.4 sigma; the same search gives 13.6 sigma for the new signal.

| Test | Signal 02 |
|---|---|
| Depth in Campaigns 5 / 16 / 18 | 747 ± 96 / 647 ± 110 / 900 ± 110 ppm |
| Depth, odd / even transits | 812 ± 88 / 720 ± 83 ppm |
| Scatter of the 27 depths | chi-squared 26 for 26 degrees of freedom |
| False-positive probability | 10.2 ± 1.1% |

Both signals come from this star. A fit to the light lost in each pixel places the 6.9135-day dip on it (chi-squared lower by 44 than without a dip), and not on the K2 target 13.9" away, where the fitted dip has the wrong sign. Gaia DR3 lists no other star within 28". The 2.7145-day signal (2.31 ± 0.10 Earth radii here) is listed as candidate EPIC 212035441.01 of that target, a red dwarf (Zink et al. 2021).

## Discussion

The false-positive probability lies above the usual 1.5% validation threshold. Nearly all of it (10%) is the chance that the planet orbits an unresolved companion star, which would make it larger; a high-resolution image would settle it. The number leaves out the red dwarf, which the pixel fit excludes, and the lower false-positive rate of stars with several candidates (Lissauer et al. 2012).
