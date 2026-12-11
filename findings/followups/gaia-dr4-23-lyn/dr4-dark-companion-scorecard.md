---
parent: gaia-dr4-23-lyn
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Undecided (Gaia DR4 1082342036450468224)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 1082342036450468224: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Not triaged by GAMS and no RV light limit excluding a star or pair.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: not triaged
- label: Orbit
  value: 'P = 8289.1 d, e = 0.59, source SUPPLEMENTARY NSS. Correlated-noise refit of the DR4 epoch astrometry: 124 transits in 36 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 1.03 +/- 0.07'
- label: Companion mass
  value: '1.52 / 1.81 / 2.12 Msun (5th/50th/95th percentile), M1 = 1.92 Msun (FLAME ±10%). Claimed: WD/NS 1.42'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); UNDECIDED with the pre-registered battery (R1). Reason: not triaged by GAMS and no RV light limit excluding a star or pair (RV light limit β<0.070 vs star 0.025 / pair 0.003)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Not triaged by GAMS and no RV light limit excluding a star or pair (RV light limit β<0.070 vs star 0.025 / pair 0.003).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
