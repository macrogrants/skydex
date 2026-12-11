---
parent: hd-67065-hd-39660-dark-companions
id: dr4-dark-companion-scorecard-192035070208792832
title: 'DR4 dark-companion scorecard: Undecided (HD 39660)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'HD 39660: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Flagged: period 352 d within 10% of 1 yr (orbit-parallax degeneracy).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: not triaged
- label: Orbit
  value: 'P = 351.6 d, e = 0.39, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 65 transits in 29 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 0.98 +/- 0.02'
- label: Companion mass
  value: '1.68 / 1.78 / 1.89 Msun (5th/50th/95th percentile), M1 = 2.24 Msun (nss_masses (GAMS)). Claimed: NS 1.82'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); SURVIVES with the pre-registered battery (R1). Reason: flagged: period 352 d within 10% of 1 yr (orbit-parallax degeneracy)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Flagged: period 352 d within 10% of 1 yr (orbit-parallax degeneracy).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
