---
parent: gaia-dr4-mass-gap-bh-pair
id: dr4-dark-companion-scorecard-5270815309109405696
title: 'DR4 dark-companion scorecard: Does not pass (Gaia DR4 5270815309109405696)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 5270815309109405696: does not pass in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Orbit not robust: not unique (best 90.7 d).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 1.08e-06)
- label: Orbit
  value: 'P = 48.3 d, e = 0.32, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 77 transits in 50 visits; period unique: False; visit bootstrap stable in 0.58 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: RED EXCESS (CE = 0.062); RV amplitude / dark prediction: n/a'
- label: Companion mass
  value: '2.25 / 3.15 / 4.27 Msun (5th/50th/95th percentile), M1 = 1.05 Msun (nss_masses (GAMS)). Claimed: NS/BH 3.16'
- label: Verdict
  value: 'DOES NOT PASS with the amended battery (R3); DOES NOT PASS with the pre-registered battery (R1). Reason: orbit not robust: not unique (best 90.7 d); bootstrap stable 0.58'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **DOES NOT PASS**. Orbit not robust: not unique (best 90.7 d); bootstrap stable 0.58.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
