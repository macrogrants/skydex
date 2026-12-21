---
parent: kic-6448982-neutron-star-candidate
id: independent-blind-dr4-confirmation
title: Independent Blind Gaia DR4 AL+RV Confirmation & Synthetic Scan-Law Stress Test
kind: follow-up
author: River Baig (@AlchemistChaos)
date: 2026-12-19
summary: Independent blind Gaia DR4 AL+RV MCMC fits across two codebases recover P~2500 d, M2=1.81-2.23 Msun (non-seismic M1) with l95<=4.2% and 0% red-noise/scan-alias mimicry, confirming Mathur (2026).
repo: https://github.com/AlchemistChaos/gaia-dr4-dark-companions/tree/v1.0.1
evidence:
  - label: Independent blind orbit
    value: "P = 2500 d, edge-on, M2 = 1.81-2.23 Msun (non-seismic M1), l95 <= 4.2%"
  - label: Synthetic null & impostor stress test
    value: "0% scan-alias / red-noise mimicry; 6.7% inner-triple mimicry; APOGEE [C/N] = -0.38"
  - label: Archive & priority credit
    value: "Independent blind recovery archived at doi:10.5281/zenodo.25403308; full discovery credit to Varun Mathur (2026-12-13)"
---

## Findings
- During an independent multi-survey search of unmassed Gaia DR4 `OrbitalPoorlyConstrained` orbits (2026-12-18/19), two separate blind MCMC pipelines independently recovered `Gaia DR4 2077614911039516928` (`KIC 6448982`) as our cleanest physical dark-companion outlier (`l95 <= 4.2%` under ZP-corrected astrometry) before our novelty audit identified Varun Mathur's prior 2026-12-13 Zenodo (`doi:10.5281/zenodo.25157482` v1 / `25165491` v2) and Skydex disclosure.
- Prior to adopting APOKASC-3's tighter asteroseismic host mass (`1.294 +/- 0.053 Msun`, yielding Mathur's `M2 = 1.74 +/- 0.09 Msun`), our independent non-seismic primary-mass clocks span `M2 = 1.81-2.23 Msun` (`1.81 Msun` from APOGEE `g R^2/G` / StarHorse `1.39-1.40 Msun`, `1.96 Msun` from Gaia XP `FLAME` `1.65 Msun`, and `2.23 Msun` from APOGEE `[C/N] = -0.38`, which overestimates `M1` on this metal-rich `[Fe/H] = +0.36` red-clump star), fully consistent with Mathur's asteroseismic mass when scaled along the mass function.
- Candidate-specific synthetic injection-recovery testing on the exact Gaia DR4 scan cadence finds `0%` scan-angle alias or red-noise false-positive mimicry and `6.7%` inner-triple mimicry, strengthening the case for spectroscopic follow-up through the 2028.5 RV maximum.

## Corrections
- **2026-12-19 (`v1.0.1`):** Corrected Gaia DR4 `solution_type` typo `OrbitalPeriodConstrained` → `OrbitalPoorlyConstrained`, expanded the non-seismic `M2` bracket from `1.96-2.23` to the full `1.81-2.23 Msun` range (explicitly noting APOGEE `g R^2/G`, Gaia XP `FLAME`, and metal-rich `[C/N]` bias), and updated `repo` link to `v1.0.1`.
