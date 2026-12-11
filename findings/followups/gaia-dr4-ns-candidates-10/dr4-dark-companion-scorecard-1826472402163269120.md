---
parent: gaia-dr4-ns-candidates-10
id: dr4-dark-companion-scorecard-1826472402163269120
title: 'DR4 dark-companion scorecard: Does not pass (Gaia DR4 1826472402163269120)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 1826472402163269120: does not pass in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). Luminous companion: red colour excess 0.066 ≥ 2σ (0.046).'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: III (P_TR = 1.69e-05)
- label: Orbit
  value: 'P = 974.7 d, e = 0.54, source GAMS (main NSS). Correlated-noise refit of the DR4 epoch astrometry: 106 transits in 40 visits; period unique: True; visit bootstrap stable in 1.00 of resamples (bar 0.90)'
- label: Light of the companion
  value: 'GAMS colour excess: RED EXCESS (CE = 0.066); RV amplitude / dark prediction: n/a'
- label: Companion mass
  value: '1.38 / 1.68 / 2.03 Msun (5th/50th/95th percentile), M1 = 0.95 Msun (nss_masses (GAMS)). Claimed: NS 1.51-1.69-1.89'
- label: Verdict
  value: 'DOES NOT PASS with the amended battery (R3); DOES NOT PASS with the pre-registered battery (R1). Reason: luminous companion: red colour excess 0.066 ≥ 2σ (0.046)'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **DOES NOT PASS**. Luminous companion: red colour excess 0.066 ≥ 2σ (0.046).
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
