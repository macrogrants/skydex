---
parent: gaia-dr4-4404112795931977984
id: technosignature-claims-scorecard
title: 'Technosignature claims scorecard (natural-dust calibration set): UNEXPLAINED by contamination (Gaia DR3 4404112795931977984)'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-13'
summary: 'Gaia DR3 4404112795931977984: UNEXPLAINED by contamination under the frozen battery of the December 2026 technosignature claims scorecard (natural-dust calibration case). UNEXPLAINED by contamination.'
repo: https://github.com/rpinho/technosignature-claims-scorecard-2026
evidence:
- label: Data checked
  value: 'AllWISE photometry against a photosphere model; Legacy Surveys DR10 Tractor forced WISE photometry and residual images; AGN and hot-DOG colours; Gaia astrometry; radio; SIMBAD and catalogues'
- label: Frozen verdict
  value: 'UNEXPLAINED by contamination'
- label: Excess
  value: 'AllWISE chi W3 = 54.7, W4 = 45.1'
- label: Note
  value: 'UNEXPLAINED by contamination. Saturated in Legacy optical, so the residual-image check is uninformative.'
---

## Findings
- This is one of eight infrared-excess claims framed as natural dust that ran through the same frozen battery as the December 2026 technosignature-framed claims, scored separately as calibration (tier N). Full table and code: https://github.com/rpinho/technosignature-claims-scorecard-2026 (DOI 10.5281/zenodo.25147066).
- Frozen verdict: **UNEXPLAINED by contamination**. UNEXPLAINED by contamination. Saturated in Legacy optical, so the residual-image check is uninformative.
- What the verdicts mean: NO EXCESS = no excess at the frozen 5-sigma threshold. SECURE or LIKELY = a contaminant test fired (LIKELY is a soft flag only; it does not mean a contaminant was shown). UNEXPLAINED by contamination = the excess is real and on the star as far as these data can tell; for a star, warm dust is the default explanation, and 5 of 6 known debris disks run as controls land there too. Unexplained is not debunked, and neither is artificial.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) did the analysis; a blind AI referee re-derived the numbers.
