---
parent: gaia-dr4-ns-candidates-10
id: dr4-dark-companion-scorecard-6687541573416724608
title: 'DR4 dark-companion scorecard: Survives (Gaia DR4 6687541573416724608)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 6687541573416724608: survives in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Dark companion supported.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 6.88e-43)
- label: Orbit
  value: 'P = 1267.2 d, e = 0.79, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 66 transits in 34 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: no red excess (CE = 0.010); RV amplitude / dark prediction: 0.97 +/- 0.07'
- label: Companion mass
  value: '1.47 / 1.59 / 1.71 Msun (5th/50th/95th percentile), M1 = 0.95 Msun (nss_masses (GAMS)). Claimed: NS 1.51-1.58-1.66'
- label: Verdict
  value: 'SURVIVES with the amended battery (R3); SURVIVES with the pre-registered battery (R1). Reason: dark companion supported'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **SURVIVES**. Dark companion supported.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
