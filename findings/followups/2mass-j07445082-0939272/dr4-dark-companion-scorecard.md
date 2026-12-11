---
parent: 2mass-j07445082-0939272
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Survives (Gaia DR4 3040827881977465344)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 3040827881977465344: survives in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Dark companion supported.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 6.4e-12)
- label: Orbit
  value: 'P = 4485.4 d, e = 0.87, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 74 transits in 36 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 1.24 +/- 0.13'
- label: Companion mass
  value: '1.38 / 1.46 / 1.55 Msun (5th/50th/95th percentile), M1 = 1.22 Msun (nss_masses (GAMS)). Claimed: DC min 1.46 (RV 2.18)'
- label: Verdict
  value: 'SURVIVES with the amended battery (R3); SURVIVES with the pre-registered battery (R1). Reason: dark companion supported'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **SURVIVES**. Dark companion supported.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
- tjayasinghe's audit of this object called its darkness undecided. This battery calls it dark (GAMS class III; RV amplitude ratio 1.24 +/- 0.13, under the 3-sigma luminous bar) and does not settle that disagreement. That audit is the more detailed one.
