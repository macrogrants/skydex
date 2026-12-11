---
parent: hd-67065-hd-39660-dark-companions
id: dr4-dark-companion-scorecard-908925688127793792
title: 'DR4 dark-companion scorecard: Undecided (HD 67065)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'HD 67065: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Not triaged by GAMS and no RV light limit excluding a star or pair.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: not triaged
- label: Orbit
  value: 'P = 1433.3 d, e = 0.56, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 64 transits in 32 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 1.05 +/- 0.03'
- label: Companion mass
  value: '1.64 / 1.69 / 1.74 Msun (5th/50th/95th percentile), M1 = 2.21 Msun (nss_masses (GAMS)). Claimed: NS 1.77'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); UNDECIDED with the pre-registered battery (R1). Reason: not triaged by GAMS and no RV light limit excluding a star or pair (RV light limit β<0.040 vs star 0.159 / pair 0.018)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Not triaged by GAMS and no RV light limit excluding a star or pair (RV light limit β<0.040 vs star 0.159 / pair 0.018).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
