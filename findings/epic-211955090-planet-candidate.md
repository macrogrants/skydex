---
id: epic-211955090-planet-candidate
name: "EPIC 211955090"
short_description: "Transit candidate of 1.3 Earth radii on a 2.87-day orbit around a late G dwarf, from K2 Campaign 5."
claim: "K2 Campaign 5 shows a 265 ppm transit signal of EPIC 211955090 (TIC 14674165) every 2.8654 days, which makes it a planet candidate of 1.32 ± 0.10 Earth radii."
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
  ra_deg: 126.785088
  dec_deg: 19.551408
  epoch_mjd: null
identifiers:
  - "EPIC 211955090"
  - "TIC 14674165"
  - "Gaia DR3 662968888365094656"
  - "Gaia DR4 662968888365094656"
summary_rows:
  - label: Period
    value: "2.86544 ± 0.00078 d"
    dim: "K2 Campaign 5"
  - label: Mid-transit
    value: "BJD_TDB 2457176.8899 ± 0.0052"
    dim: "Reference epoch of the fit"
  - label: Depth
    value: "265 ± 36 ppm"
    dim: "25 transits of 2.1 h"
  - label: Radius
    value: "1.32 ± 0.10 Earth radii"
    dim: "Rp/Rs = 0.0152 ± 0.0010"
  - label: Signal strength
    value: "8.6 sigma"
    dim: "Box Least Squares, average of EVEREST and K2SFF; 6.5 sigma in new photometry"
  - label: Equilibrium temperature
    value: "1190 ± 40 K"
    dim: "Zero albedo, full heat redistribution"
  - label: False-positive probability
    value: "11.2 ± 0.7%"
    dim: "TRICERATOPS, 12 runs; eclipsing-binary scenarios 0.05%"
  - label: Host star
    value: "G = 14.75, 5390 K, 0.80 ± 0.03 solar radii, 651 pc"
    dim: "Gaia DR4 and 2MASS; RUWE 1.02, radial velocity 67.9 ± 6.0 km/s"
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from mid-transit"
    y_label: "Flux change (ppm)"
    y_ref: 0
    series:
      - label: "K2 Campaign 5, half-hour averages"
        points: [[-9.75, -29.3, 52.3], [-9.25, 50.7, 52.3], [-8.75, -11.5, 52.3], [-8.25, 5.4, 54.6], [-7.75, -31.2, 51.2], [-7.25, -63.7, 54.6], [-6.75, -114.4, 54.6], [-6.25, 16.0, 51.2], [-5.75, 75.6, 52.3], [-5.25, -81.2, 52.3], [-4.75, 44.3, 54.6], [-4.25, -39.0, 53.4], [-3.75, 5.4, 51.2], [-3.25, -59.6, 51.2], [-2.75, -46.4, 53.4], [-2.25, 31.3, 51.2], [-1.75, -53.7, 51.2], [-1.25, -81.9, 54.6], [-0.75, -188.0, 58.7], [-0.25, -313.7, 52.3], [0.25, -255.7, 50.2], [0.75, -178.4, 50.2], [1.25, -58.3, 52.3], [1.75, 57.5, 51.2], [2.25, -38.4, 50.2], [2.75, 20.5, 51.2], [3.25, 101.3, 55.9], [3.75, -116.9, 50.2], [4.25, -48.0, 52.3], [4.75, 18.2, 53.4], [5.25, 122.5, 51.2], [5.75, 52.0, 53.4], [6.25, -71.8, 50.2], [6.75, -23.8, 55.9], [7.25, 52.7, 53.4], [7.75, 37.1, 51.2], [8.25, 3.2, 51.2], [8.75, -6.1, 57.3], [9.25, 87.2, 53.4], [9.75, -19.0, 52.3]]
reproduce:
  command: "python findings/code/epic-211955090-planet-candidate/check_signal.py"
  files:
    - path: findings/code/epic-211955090-planet-candidate/check_signal.py
      label: Recovers the signal from the public light curves
    - path: findings/code/epic-211955090-planet-candidate/joint_photometry.py
      label: New photometry from the public pixel file
    - path: findings/code/epic-211955090-planet-candidate/comparison_test.csv
      label: Chance signals and injected planets in 56 comparison stars
    - path: findings/code/epic-211955090-planet-candidate/folded_light_curve.csv
      label: Folded light curve
    - path: findings/code/epic-211955090-planet-candidate/transit_depths.csv
      label: Depth and mid-transit time of each transit
    - path: findings/code/epic-211955090-planet-candidate/joint_photometry_depths.csv
      label: Depth of each transit in the new photometry
    - path: findings/code/epic-211955090-planet-candidate/triceratops_runs.csv
      label: False-positive probability, 12 runs
  repo: null
  data_inputs: "EVEREST v2 and K2SFF light curves and target pixel file of Campaign 5 (MAST)"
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
  sources: ["NASA Exoplanet Archive", "ADS full-text search", "ExoFOP (including follow-up records)", "tables of more than 50 K2 papers, including Livingston et al. 2018, Mayo et al. 2018, Dattilo et al. 2019 and Zink et al. 2021", "PhD theses of Hidalgo Soto (2020) and Georgieva (2018)", "Marion Survey", "Planet Hunters Talk", "Zenodo", "GitHub", "Skydex"]
  result: "No earlier report of a transit signal or planet candidate for this star was found. SIMBAD was not searched."
reported_to: "not yet"
---

## Plain-language summary

A star somewhat smaller and cooler than the Sun, 2,100 light-years away, dims by about 0.03% every 2.9 days, as a planet a third wider than Earth would make it do.

## Introduction

We searched 20,756 single-campaign K2 light curves of dwarf stars for transits, using the average of two independent reductions. About 0.5 chance signals as strong as this one are expected in a search of that size, so the published light curves alone do not settle it. We therefore measured this star, and two other borderline candidates, again from the pixels.

## Methods

We averaged the EVEREST and K2SFF light curves, removed slow trends, and ran a Box Least Squares search. The new photometry fits the star's variability, the pointing-related noise and the transit in one Gaussian-process model of the pixel data, so no separate correction step can create or weaken a dip. To calibrate it, we measured 71 chance signals in 56 Campaign 5 stars of similar brightness (the strongest signals of their inverted light curves) in the same way, along with injected planets. The pass mark was fixed before the star itself was measured. Transit parameters come from an MCMC fit with a stellar-density prior, the stellar radius from 2MASS and Gaia DR4, and the false-positive probability from TRICERATOPS (Giacalone et al. 2021).

## Results

The 2.865-day period is the strongest in the averaged light curve, in EVEREST and in K2SFF separately, and in the new photometry. In 1,000 versions of the averaged light curve with each 7-day block shifted by a random time, the strongest false signal reaches 7.4 sigma, against 8.6 sigma for the real curve.

The new photometry gives 6.5 sigma, 76% of the published strength. Only 7 of the 71 chance signals keep that much, which lowers the expected number of chance signals in the whole search from 0.5 to 0.06.

| Test | Published light curves | New photometry |
|---|---|---|
| Depth, all transits | 265 ± 36 ppm | 356 ± 55 ppm |
| Depth, first / second half | 347 ± 49 / 170 ± 53 ppm | 371 ± 75 / 339 ± 80 ppm |
| Depth, odd / even transits | 244 ± 50 / 287 ± 52 ppm | 327 ± 76 / 389 ± 79 ppm |

The nearest other star in the TESS Input Catalog lies 36" away and is 4.4 magnitudes fainter. A fit to the individual pixels places the dimming 0.9" from the star, at 2.4 sigma.

## Discussion

The K2SC light curve (Aigrain et al. 2016) shows the dip at 4.3 sigma (212 ± 49 ppm), but longer periods are stronger there. The false-positive probability lies above the usual 1.5% validation threshold; nearly all of it is the chance that the planet orbits an unresolved companion star, which would make it larger. A high-resolution image would settle that.
