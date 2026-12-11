---
parent: gaia-dr4-201704622143041152
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Undecided (Gaia DR4 201704622143041152)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 201704622143041152: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Period not pinned down by DR4 (bootstrap stable 0.40).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 0.00374)
- label: Orbit
  value: 'P = 1881.0 d, e = 0.29, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 66 transits in 32 visits; period unique: True; visit bootstrap stable in 0.40 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 1.42 +/- 0.25'
- label: Companion mass
  value: '2.19 / 2.59 / 3.01 Msun (5th/50th/95th percentile), M1 = 2.43 Msun (nss_masses (GAMS)). Claimed: BH 3.2-5.0'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); SURVIVES with the pre-registered battery (R1). Reason: period not pinned down by DR4 (bootstrap stable 0.40); 57 of 64 real orbits injected at P = 1700-3500 d with delta-chi2 = 500-3000 fail this bootstrap too, so it is not taken as evidence against the companion (delta-chi2 here 3052; delta-chi2 above the injected range, so this is an extrapolation)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Period not pinned down by DR4 (bootstrap stable 0.40); 57 of 64 real orbits injected at P = 1700-3500 d with delta-chi2 = 500-3000 fail this bootstrap too, so it is not taken as evidence against the companion (delta-chi2 here 3052; delta-chi2 above the injected range, so this is an extrapolation).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
