---
parent: gaia-bhoi-059-probable-black-hole
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Survives (Gaia DR4 2232326539342829056)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 2232326539342829056: survives in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Dark companion supported.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: not triaged
- label: Orbit
  value: 'P = 141.6 d, e = 0.36, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 81 transits in 49 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 0.93 +/- 0.07 (K from Mathur 2026 HERMES, Zenodo 10.5281/zenodo.25082950)'
- label: Companion mass
  value: '7.90 / 8.79 / 9.73 Msun (5th/50th/95th percentile), M1 = 4.91 Msun (FLAME ±10%). Claimed: BH 8.5 +0.7/-0.6'
- label: Verdict
  value: 'SURVIVES with the amended battery (R3); UNDECIDED with the pre-registered battery (R1). Reason: dark companion supported'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107656, all versions).
- Verdict: **SURVIVES**. Dark companion supported.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
- v1.0.1: this row's RV light test uses Varun Mathur's line-by-line HERMES amplitude (K = 28.5 +/- 2.1 km/s from five He I lines in the 12 public HERMES spectra; Zenodo 10.5281/zenodo.25082950). DR4 has no RV for this star, so v1.0 had this row UNDECIDED. With that amplitude the ratio to the dark-companion prediction is 0.93 +/- 0.07, and the verdict is SURVIVES, BH by mass. Thanks to Varun for pointing it out.
