---
parent: gaia-dr4-hr-9107
id: dr4-dark-companion-scorecard
title: 'DR4 dark-companion scorecard: Undecided (Gaia DR4 2876698936572615424)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 2876698936572615424: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Flagged: harmonic 0.31.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: II (P_TR = 0.794)
- label: Orbit
  value: 'P = 700.6 d, e = 0.75, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 72 transits in 35 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: 0.16 +/- 0.11'
- label: Companion mass
  value: '1.07 / 1.15 / 1.22 Msun (5th/50th/95th percentile), M1 = 1.14 Msun (nss_masses (GAMS)). Claimed: NS >=1.631'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); UNDECIDED with the pre-registered battery (R1). Reason: flagged: harmonic 0.31; RV amplitude below the dark-companion prediction (ratio 0.16±0.11): astrometric and RV orbits disagree'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. Flagged: harmonic 0.31; RV amplitude below the dark-companion prediction (ratio 0.16±0.11): astrometric and RV orbits disagree.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
