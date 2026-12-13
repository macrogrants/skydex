---
parent: elg-4-j141635
id: technosignature-claims-scorecard
title: 'Technosignature claims scorecard: UNEXPLAINED by contamination (ELG-4 (WISEA J141635.61+135935.0))'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-13'
summary: 'ELG-4 (WISEA J141635.61+135935.0): UNEXPLAINED by contamination in a frozen-battery scorecard of the 24 infrared-excess technosignature-framed claims of December 2026. Group E1, excess on the star with no W3 neighbour within 7" (on-star chi 36).'
repo: https://github.com/rpinho/technosignature-claims-scorecard-2026
evidence:
- label: Data checked
  value: 'AllWISE photometry against a photosphere model; Legacy Surveys DR10 Tractor forced WISE photometry and residual images; AGN and hot-DOG colours; Gaia astrometry; NEOWISE; radio (NVSS, FIRST, VLASS, LoTSS-DR2, RACS); SIMBAD and catalogues'
- label: Frozen verdict
  value: 'UNEXPLAINED by contamination'
- label: Excess
  value: 'AllWISE chi W3 = 23.3, W4 = 17.0'
- label: Post-hoc deblend
  value: 'Group E1, excess on the star with no W3 neighbour within 7" (on-star chi 36). Nothing the battery ran found a contaminant, but the star saturates in Legacy optical, so the residual-image check is uninformative. The discoverer''s README calls a warm circumstellar debris disk the leading natural interpretation.'
- label: NEOWISE (informational)
  value: 'Small NEOWISE variability (dW1 0.06 / dW2 0.07 mag).'
---

## Findings
- This is one row of a scorecard of the 24 infrared-excess technosignature-framed claims found in public feeds, 1-13 December 2026, run through one battery frozen before any claim was looked at, with known debris disks, a hot dust-obscured galaxy and 20 plain stars as controls run first. Full table, code, amendments and two blind referee reports: https://github.com/rpinho/technosignature-claims-scorecard-2026 (DOI 10.5281/zenodo.25147066).
- Frozen verdict: **UNEXPLAINED by contamination**.
- Post hoc (reported next to the frozen verdict, not replacing it): Group E1, excess on the star with no W3 neighbour within 7" (on-star chi 36). Nothing the battery ran found a contaminant, but the star saturates in Legacy optical, so the residual-image check is uninformative. The discoverer's README calls a warm circumstellar debris disk the leading natural interpretation.
- What the verdicts mean: NO EXCESS = no excess at the frozen 5-sigma threshold. SECURE or LIKELY = a contaminant test fired (LIKELY is a soft flag only; it does not mean a contaminant was shown). UNEXPLAINED by contamination = the excess is real and on the star as far as these data can tell; for a star, warm dust is the default explanation, and 5 of 6 known debris disks run as controls land there too. Unexplained is not debunked, and neither is artificial.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) did the analysis; a blind AI referee re-derived the numbers.
