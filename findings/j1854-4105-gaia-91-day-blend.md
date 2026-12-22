---
id: j1854-4105-gaia-91-day-blend
name: How a close stellar blend mimics a 91-day astrometric orbit in J1854+4105
short_description: Gaia’s changing view of two stars can mimic a three-month orbit.
claim: >-
  Our 91.306-day fit to Gaia DR4 epoch positions has a plausible blend explanation.
  Sampling the catalogued pair at the actual scan angles gives a 91.346-day peak without a short orbit.
claim_type: artifact reconstruction
kind: astrometric-orbit-audit
uat: [Astrometry, Astrometric binary stars, White dwarf stars]
moving: false
discoverer: 'Project Doppelgänger (@sloan111)'
discovered_date: '2026-12-22'
viewer: figure
coords:
  ra_deg: 283.6876458893625
  dec_deg: 41.08752339222654
  epoch_mjd: 57936.375
identifiers:
  - Gaia DR4 2103701133642569728
  - Gaia DR3 2103701133641227264
  - WDJ185445.04+410515.40
  - 2MASS J18544506+4105153
  - KIC 5769827
  - TIC 350987724
  - LAMOST DR5 576414148
  - PS1 157302836876805683
  - WISEA J185445.09+410515.6
images:
  survey: ps1
  fov_arcsec: 24
  figure: findings/assets/j1854-4105-gaia-91-day-blend/evidence.webp
  figure_caption: >-
    Top, fraction of weighted residual power explained after fitting position, proper motion and parallax.
    The line marks a quarter year. Below, Gaia residuals by multiple-peak flag and Pan-STARRS1 offsets
    along and across the pair after projection perpendicular to the zenith. Bars show leave-one-night-out ranges.
    The sky cutout is for identification only.
summary_rows:
  - {label: Apparent orbit, value: '91.306 d'}
  - {label: Simulated blend, value: '91.346 d'}
  - {label: Gaia pair, value: '225.59 mas at 63.45°'}
  - {label: Predicted axis, value: '64° on a 2° grid'}
reproduce:
  command: python3 findings/code/j1854-4105-gaia-91-day-blend/analyze.py
  files:
    - {path: findings/code/j1854-4105-gaia-91-day-blend/README.md, label: Methods and provenance}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/analyze.py, label: Fits and timing controls}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/search.py, label: Transit reduction and search}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/simulate.py, label: Replay all 3328 J1854 injection trials}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/verify_inputs.py, label: Check tables against archive downloads}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/figure.py, label: Plot generator}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/transits.csv, label: Along-scan transit estimates}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/components.csv, label: Gaia pair parameters}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/colour.csv, label: PS1 tangent-plane offsets}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/spectrum.csv, label: LAMOST template projections}
    - {path: findings/code/j1854-4105-gaia-91-day-blend/aggregate.csv, label: Aggregate injection counts for seven cadences}
  data_inputs: >-
    Gaia DR4 EPOCH_ASTROMETRY and gaia_source_environment for parent 2103701133642569728,
    PS1 DR2 detections for 157302836876805683, LAMOST DR5 spectrum 576414148 and SDSS spectral templates.
    See README for public queries and simulation commands.
credit:
  observed_by: ESA Gaia, Pan-STARRS1, LAMOST and SDSS
  measured_by: Gaia DPAC and survey pipelines. Derived positions, projections and fits by Project Doppelgänger.
  found_by: >-
    Project Doppelgänger (@sloan111). OpenAI Codex executed the numerical analysis, checks and writing,
    with ChatGPT research direction and project-owner coordination and authorization.
data:
  survey: Gaia, Pan-STARRS1, LAMOST and SDSS
  release: Gaia DR4, PS1 DR2, LAMOST DR5, SDSS legacy spectral templates
  usage_rules: Public archive measurements and derived products. Survey credits and source links in README.
known_check:
  date: '2026-12-22'
  sources:
    - SIMBAD and linked literature, VizieR, NED, VSX, TIC, ExoFOP and AllWISE
    - Gaia DR3 and DR4 NSS, DR4 black-hole and exoplanet candidate tables
    - OpenAlex, arXiv, Zenodo, SkyDex findings, supplementary tables and pull requests
  result: >-
    Known hot white dwarf and infrared excess. Published Kepler variability near eight days.
    The Gaia component detections and general scan-angle alias are known. No matching catalogue orbit
    or prior source-specific reconstruction located in these checks. See README for limits.
reported_to: "not yet"
---

## Plain-language summary

Two stars look like one from some directions. As Gaia changed direction, their combined light appeared to move on a three-month cycle that we could reproduce without putting either star on that orbit.

## Introduction

[Holl et al. (2023)](https://doi.org/10.1051/0004-6361/202245353) simulated scan-angle aliases, [Arenou et al. (DR4)](https://arxiv.org/abs/2612.04623) identified a suspect 92-day sequence, and [Mathur’s SkyDex audit](https://skydex.org/gaia-dr4-quarter-year-black-hole-candidates) tested ten rejected black-hole candidates. Here we reconstruct our own apparent orbit at a different source, KIC 5769827, already known for [eight-day photometric variability](https://doi.org/10.1093/mnras/stu2577) and [infrared excess](https://doi.org/10.1051/0004-6361/202347368).

## Methods

We reduced 91 Gaia DR4 transits to 87 usable positions, fitted 71 early visits and scored predictions on 16 later visits. Before consulting the [Gaia source-environment catalogue](https://arxiv.org/abs/2612.03779), a scan-direction fit predicted an axis of 64° on a 2° grid. We then projected the catalogue pair onto each scan and modelled the centroid bias as the flux ratio times signed separation times a Gaussian overlap factor.

## Results

The full eccentric fit gave 91.306 days and a 5.99 mas photocentre semimajor axis. Gaia lists a pair at 225.59 mas and 63.45°, with G magnitudes 16.54 and 18.90. The catalogue and fit share Gaia observations, and projected separation distinguished multiple-peak visits with AUC 0.931.

| Circular search on early visits | Peak, days | Power at four cycles per year |
|---|---:|---:|
| Measured positions | 91.316 | 83.4% |
| Blend only, 45 mas width | 91.346 | 88.8% |
| Blend only, 55 mas width | 91.302 | 93.4% |

The static fit beat the circular orbit on later visits, with capped daily loss 190 versus 630. Independent Pan-STARRS1 images placed z light 121 mas toward the secondary from g after a zenith projection (109–132 mas deleting one night, −4 mas transverse). The independent, noisy LAMOST spectrum supports cool stellar light, with most template discrimination near 7000 Å.

## Discussion

Across 8,192 targeted searches, requiring the orbit to beat a static scan response in training and prediction retained 2,725 of 2,779 passing circular injections and zero of 524 passing contaminants, many generated from the fitted shapes. In 1,280 harder trials the same checks retained only 49 of 69 passing 0.50 mas orbits in isolation and zero of 139 passes with an added blend. Treat scan dependence as a warning flag. A blend explains the peak, while binding and additional companions remain open.
