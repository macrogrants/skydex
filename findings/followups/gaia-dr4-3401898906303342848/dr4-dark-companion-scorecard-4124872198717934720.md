---
parent: gaia-dr4-3401898906303342848
id: dr4-dark-companion-scorecard-4124872198717934720
title: 'DR4 dark-companion scorecard: Undecided (Gaia DR4 4124872198717934720)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-11'
summary: 'Gaia DR4 4124872198717934720: undecided in a scorecard of all Skydex DR4 dark-companion claims (GAMS triage, epoch-astrometry refit, RV light test, mass limits). SB1 orbit only: darkness cannot be shown from the orbit.'
repo: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard
evidence:
- label: Data checked
  value: Gaia DR4 nss_two_body_orbit (+supp, bh), gaia_source, ap_xp, DataLink EPOCH_ASTROMETRY and EPOCH_PARAMETERS_RVS_SINGLE (ESA archive); GAMS triage catalogue (Shahaf et al., arXiv:2612.15890); Hipparcos new reduction + DR3 for the PMa
- label: GAMS triage class
  value: SB1-only
- label: Orbit
  value: 'SB1 orbit only (P = 38.9 d): no astrometric orbit in DR4, so no refit'
- label: Light of the companion
  value: 'GAMS colour excess: n/a; RV amplitude / dark prediction: n/a'
- label: Companion mass
  value: '3.30 / 3.77 / 4.28 Msun (5th/50th/95th percentile), M1 = 2.98 Msun (FLAME ±10%). Claimed: BH (pair member)'
- label: Verdict
  value: 'UNDECIDED with the amended battery (R3); UNDECIDED with the pre-registered battery (R1). Reason: SB1 orbit only: darkness cannot be shown from the orbit'
---

## Findings
- This is one row of a scorecard of all 84 Skydex DR4 dark-companion claims, run with one battery frozen before the run (R1) and an amended version (R3) whose post-hoc changes are all disclosed. Full table, code and amendments: https://github.com/rpinho/gaia-dr4-dark-companion-scorecard (DOI 10.5281/zenodo.25107657).
- Verdict: **UNDECIDED**. SB1 orbit only: darkness cannot be shown from the orbit.
- SURVIVES means the claim passed every test in the battery. It is not a confirmation. UNDECIDED means a dark companion is not excluded but not shown either.
- The battery builds on the GAMS triage by Shahaf et al. and was checked against tjayasinghe's audits on Skydex. The frozen version missed that check (11 of 14 verdicts); the amended one matches 13 of 14, with changes motivated by those same audits.
