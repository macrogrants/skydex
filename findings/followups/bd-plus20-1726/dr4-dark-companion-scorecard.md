---
parent: bd-plus20-1726
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Does not pass (Gaia DR4 3363580037019496576)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 3363580037019496576: does not pass in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Luminous companion: red colour excess 0.154 ≥ 2σ (0.033).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: I (P_TR = 1)
- label: Orbit
  value: 'P = 1278.4 d, e = 0.36, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 69 transits in 30 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: RED EXCESS (CE = 0.154); RV amplitude / dark prediction: 1.01 +/- 0.01'
- label: Companion mass
  value: '0.34 / 0.34 / 0.35 Msun (5th/50th/95th percentile), M1 = 0.79 Msun (nss_masses (GAMS)). Claimed: WD 0.34 (He WD)'
- label: Verdict
  value: 'DOES NOT PASS with the amended battery (R3); DOES NOT PASS with the pre-registered battery (R1). Reason: luminous companion: red colour excess 0.154 ≥ 2σ (0.033)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **DOES NOT PASS**. Luminous companion: red colour excess 0.154 ≥ 2σ (0.033).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
