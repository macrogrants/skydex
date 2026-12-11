---
parent: gaia-bh-4041396
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Undecided (Gaia DR4 4041396206419566464)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 4041396206419566464: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Period not pinned down by DR4 (bootstrap stable 0.58).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 0.00176)
- label: Orbit
  value: 'P = 1576.1 d, e = 0.57, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 83 transits in 29 visits; period unique: True; visit bootstrap stable in 0.58 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: n/a'
- label: Companion mass
  value: '2.28 / 3.52 / 5.21 Msun (5th/50th/95th percentile), M1 = 1.62 Msun (nss_masses (GAMS)). Claimed: BH f(M)=1.51-2.76'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); SURVIVES with the pre-registered battery (R1). Reason: period not pinned down by DR4 (bootstrap stable 0.58); 57 of 64 real orbits injected at P = 1700-3500 d with delta-chi2 = 500-3000 fail this bootstrap too, so it is not taken as evidence against the companion (delta-chi2 here 696; P below the injected range (1700 d), so this is an extrapolation)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Period not pinned down by DR4 (bootstrap stable 0.58); 57 of 64 real orbits injected at P = 1700-3500 d with delta-chi2 = 500-3000 fail this bootstrap too, so it is not taken as evidence against the companion (delta-chi2 here 696; P below the injected range (1700 d), so this is an extrapolation).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
