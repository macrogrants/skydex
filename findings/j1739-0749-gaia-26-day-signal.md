---
id: j1739-0749-gaia-26-day-signal
name: A tentative 25.86-day astrometric signal in J1739+0749
short_description: A star’s apparent wobble recurs, but two detector groups disagree.
claim: >-
  WDJ173914.83+074900.62 has a candidate 25.86-day photocentre signal in Gaia DR4 epoch astrometry.
  Only five later days test the prediction, and reversing the detector split substantially weakens it.
claim_type: candidate signal
kind: astrometric-period-candidate
uat: [Astrometry, White dwarf stars, Astrometric binary stars]
moving: false
discoverer: 'Project Doppelgänger (@sloan111)'
discovered_date: '2026-12-21'
viewer: figure
coords:
  ra_deg: 264.8119025418023
  dec_deg: 7.81683115846843
  epoch_mjd: 57936.375
identifiers:
  - Gaia DR4 4487324209581137152
  - Gaia DR3 4487324209581137152
  - WDJ173914.83+074900.62
  - 2MASS J17391482+0749006
  - TIC 277822702
  - SDSS DR9 1237662981569380938
images:
  survey: ps1
  fov_arcsec: 24
  figure: findings/assets/j1739-0749-gaia-26-day-signal/evidence.webp
  figure_caption: >-
    Top, observed and fitted along-scan displacements relative to the early five-parameter model.
    The dashed line is equality. Bars give formal transit errors with a 0.08 mas floor.
    Below, the five later days scored with all detectors or with one detector group predicting the other.
    Group measurements share Gaia observations.
summary_rows:
  - {label: Training period, value: '25.851 d'}
  - {label: All visits with free eccentricity, value: '25.863 d'}
  - {label: Later days won, value: '3 of 5'}
  - {label: Status, value: 'Exploratory'}
reproduce:
  command: OPENBLAS_NUM_THREADS=1 python3 findings/code/j1739-0749-gaia-26-day-signal/analyze.py
  files:
    - {path: findings/code/j1739-0749-gaia-26-day-signal/README.md, label: Methods and prior identifications}
    - {path: findings/code/j1739-0749-gaia-26-day-signal/analyze.py, label: Signal fits and falsification tests}
    - {path: findings/code/j1739-0749-gaia-26-day-signal/search.py, label: Original period search and scoring}
    - {path: findings/code/j1739-0749-gaia-26-day-signal/reduce.py, label: Rebuild from Gaia epoch astrometry}
    - {path: findings/code/j1739-0749-gaia-26-day-signal/figure.py, label: Figure generator}
    - {path: findings/code/j1739-0749-gaia-26-day-signal/transits.csv, label: Derived positions and detector splits}
  data_inputs: Gaia DR4 EPOCH_ASTROMETRY for 4487324209581137152. See README for archive link and replay instructions.
credit:
  observed_by: ESA Gaia
  measured_by: Gaia DPAC. Project Doppelgänger reduced epoch positions and fitted the signal.
  found_by: >-
    Project Doppelgänger (@sloan111). OpenAI Codex executed the analysis, checks and writing,
    with ChatGPT research direction and project-owner coordination and authorization.
data:
  survey: Gaia
  release: Gaia DR4 epoch astrometry
  usage_rules: Public ESA archive data. Derived transit estimates only. Credits in README.
known_check:
  date: '2026-12-22'
  sources:
    - SIMBAD and references, VizieR, NED, VSX, TIC, ExoFOP, 2MASS and AllWISE
    - Gaia NSS DR3 and DR4, DR4 black-hole and exoplanet tables
    - SkyDex findings, supporting files and PRs, OpenAlex, arXiv and Zenodo
  result: >-
    Known candidate extremely low-mass white dwarf. No matching two-body catalogue orbit or earlier
    25.86-day analysis found in the checked sources. No independent orbital verification.
reported_to: "not yet"
---

## Plain-language summary

Gaia measured a repeating shift in where this star appears on the sky. A faint companion could cause the shift, but the prediction weakens sharply when we change which detectors supply the measurements.

## Introduction

[Pelisoli & Vos (2019)](https://doi.org/10.1093/mnras/stz1876) already listed this star as an extremely low-mass white dwarf candidate. The question here is whether its Gaia positions support a particular period. [Holl et al. (2023)](https://doi.org/10.1051/0004-6361/202245353) showed how the direction in which Gaia scans a source can mimic orbital motion.

## Methods

In an exploratory search of 2,389 Gaia DR4 position series, seven sources passed both the training and later prediction tests. For this source we fitted a circular orbit plus position, proper motion and parallax to 68 visits before J2019.0 and predicted seven visits on five later days. We repeated the search with half-year blocks removed, tried a static scan-direction model and split the astrometric detectors into odd and even groups.

## Results

Training gave 25.851 days. All 11 half-year deletions from the full series gave 25.796–25.845 days. On all 75 visits the circular fit gave 25.837 days, while allowing eccentricity gave 25.863 days, a photocentre semimajor axis of 1.055 mas and a parallax of 9.578 mas.

| Forecast | Gain over single star | Gain over best alternative |
|---|---:|---:|
| All detectors | +14.79 | +10.39 |
| Odd predicting even | +11.87 | +5.78 |
| Even predicting odd | +0.58 | −3.83 |

Only three later days favoured the orbit. Removing the strongest leaves +1.91, below the original threshold of +9. The orbit beat the separate scan-direction model by 8.61 loss units, but the odd-minus-even differences also improve at the fitted orbital shape, where actual sky motion should largely cancel.

## Discussion

If the motion is Keplerian and the secondary supplies negligible light, the fitted scale implies about 0.60 solar masses for the companion given a 0.305 solar-mass primary, or 0.81 for a 0.60 solar-mass primary. Light from both stars, a blend or correlated detector errors could change that interpretation. These Gaia splits share observations and cannot establish a companion or its type.
