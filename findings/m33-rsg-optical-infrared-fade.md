---
id: m33-rsg-optical-infrared-fade
name: Optical fading and infrared reddening at an M33 red supergiant
short_description: A red supergiant faded to half its early red brightness as an infrared source at the same position grew redder
claim: LGGS J013310.71+302714.9 faded by 0.81 and 0.72 mag in ZTF r in 2024 and 2025. The coincident unresolved NEOWISE source reddened by 0.139 mag in W1−W2, with a possible association to the optical source.
claim_type: candidate
kind: stellar variability
uat:
- Red supergiant stars
- Infrared photometry
- Stellar photometry
moving: false
hunt: episodic-mass-ejections-massive-stars
discoverer: Wentao Li (@VictorLiwentao)
github:
- VictorLiwentao
discovered_date: '2026-12-22'
viewer: figure
images:
  cutout: null
  figure: findings/assets/m33-rsg-optical-infrared-fade/figure.png
  figure_caption: ZTF nightly points and annual medians above, NEOWISE pass medians below. The bands use their own early baselines.
coords:
  ra_deg: 23.29445833
  dec_deg: 30.45408333
  epoch_mjd: null
identifiers:
- LGGS J013310.71+302714.9
- Gaia DR3 303282724697220096
- AllWISE J013310.64+302714.6
- ZTF 1648211400076161
- ZTF 651303400015892
viewer_data: {}
reproduce:
  command: cd findings/code/m33-rsg-optical-infrared-fade && python3 replay.py && python3 figure.py
  files:
  - path: findings/code/m33-rsg-optical-infrared-fade/README.md
    label: README.md
  - path: findings/code/m33-rsg-optical-infrared-fade/replay.py
    label: replay.py
  - path: findings/code/m33-rsg-optical-infrared-fade/checks.csv
    label: checks.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/fetch.py
    label: fetch.py
  - path: findings/code/m33-rsg-optical-infrared-fade/figure.py
    label: figure.py
  - path: findings/code/m33-rsg-optical-infrared-fade/independent_plan.md
    label: independent_plan.md
  - path: findings/code/m33-rsg-optical-infrared-fade/ircheck.py
    label: ircheck.py
  - path: findings/code/m33-rsg-optical-infrared-fade/ircontrols.py
    label: ircontrols.py
  - path: findings/code/m33-rsg-optical-infrared-fade/optical_plan.md
    label: optical_plan.md
  - path: findings/code/m33-rsg-optical-infrared-fade/phot.py
    label: phot.py
  - path: findings/code/m33-rsg-optical-infrared-fade/requirements.txt
    label: requirements.txt
  - path: findings/code/m33-rsg-optical-infrared-fade/results/M31.csv
    label: M31.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/M33-1675.csv
    label: M33-1675.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/M33.csv
    label: M33.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/band_controls.csv
    label: band_controls.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/blends.csv
    label: blends.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/changes.csv
    label: changes.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/clean_m33.csv
    label: clean_m33.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/epochs.csv
    label: epochs.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/forecasts.csv
    label: forecasts.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/infrared.csv
    label: infrared.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/matched.csv
    label: matched.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/permutations.csv
    label: permutations.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/results/ps1.csv
    label: ps1.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/sources.csv
    label: sources.csv
  - path: findings/code/m33-rsg-optical-infrared-fade/ztf_sources.csv
    label: ztf_sources.csv
credit:
  observed_by: Zwicky Transient Facility, NASA NEOWISE and Pan-STARRS
  measured_by: ZTF and NEOWISE pipelines. Multiband measurements and matched controls by Wentao Li with AI assistance.
  found_by: Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
data:
  survey: ZTF, NEOWISE-R, Pan-STARRS, LGGS, Gaia
  release: ZTF DR24, NEOWISE-R single exposures through 2024, Pan-STARRS DR2, Gaia DR3 and Massey et al. 2021
  usage_rules: Public archival observations. Attached tables are derived measurements. See README.md for survey acknowledgements.
known_check:
  date: '2026-12-22'
  sources:
  - Massey et al. 2006 and 2021, LGGS and M33 1675
  - Alexeeva and Zhao 2022, Table 1 entry 52
  - Gaia DR3, Pan-STARRS DR2, AllWISE, AAVSO VSX via CfA VizieR
  - OpenAlex and DataCite, Skydex index and repository, public full-text searches
  - Pinho 2026, Zenodo 25243217, including the SIMBAD input list and reported candidates
  - TIC 61289411, ExoFOP, arXiv, NED and Zenodo. Direct SIMBAD access failed.
  result: The star and a coincident nebula are cataloged. The second hit was reported as an LBV candidate. Pinho included the star in an input catalog. In the sources reviewed, we found no earlier report of the 2023–25 optical fading together with the infrared reddening at this position.
reported_to: not yet
---

## Plain-language summary

A red supergiant in the Triangulum Galaxy was about half as bright in red light in 2024 and 2025 as it had been during our early observations. An infrared telescope also saw the light at that position grow redder, although its view includes nearby sources.

## Introduction

[Massey et al.](https://doi.org/10.26093/cds/vizier.51610079) list M33 object 1675 as a red supergiant with an estimated luminosity of 100,000 Suns. [Pinho 2026](https://doi.org/10.5281/zenodo.25243217) listed this star in the input catalog as 2MASS J01331067+3027146. We tested whether the faint state of LGGS J013310.71+302714.9 persisted across wavelengths and exceeded earlier variability.

## Methods

We screened 14,906 positions with sufficient ZTF r coverage in M31 and M33, requiring two usable late years with annual medians at least 0.60 magnitude fainter than the 2018–20 baseline and bright quartiles at least 0.35 magnitude fainter. We checked the target against 104 similar M33 stars and fitted a sinusoid to 117 early i-band nights, reserving 47 later nights for comparison. We grouped 283 measurements from the independent NEOWISE survey within two arcseconds into 22 passes, weighting each pass equally.

## Results

Both r hits also faded in i. The other hit is a [known luminous blue variable candidate](https://doi.org/10.3847/2515-5172/acd54d). None of the 104 comparison stars passed either band’s test, and all 47 late i measurements of the red supergiant were fainter than the early sinusoidal prediction.

| Band | Comparison | Change in magnitude |
|---|---|---:|
| ZTF r | 2024, 2025 versus 2018–19 | +0.814, +0.724 |
| ZTF i | 2023, 2024 versus 2018–20 | +0.552, +0.936 |
| NEOWISE W1, W2 | 2023–24 versus 2018–20 | +0.175, +0.034 |
| NEOWISE W1−W2 | Same passes, paired exposures | +0.139 |

Deleting one infrared pass from each interval gives a color change of +0.122 to +0.156 mag. None of 34 nearby W1 comparison sources faded as much under the single-band quality cut.

## Discussion

The star remained visible, and the 2025 r change falls to 0.438 mag if 2018 alone sets the baseline. The crowded infrared beam and a [nebular spectrum at the same position](https://doi.org/10.3847/1538-4357/ac38ab) complicate attribution. Resolved infrared imaging and a new optical spectrum could help distinguish ordinary variability, cooling and circumstellar dust. The data establish neither an ejection nor a collapse.

## Corrections

2026-12-22 — Added the earlier catalog match and clarified the scope of the priority search. The measurements are unchanged.
