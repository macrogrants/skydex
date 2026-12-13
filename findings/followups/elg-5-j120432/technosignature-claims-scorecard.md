---
parent: elg-5-j120432
id: technosignature-claims-scorecard
title: 'Technosignature claims scorecard: natural explanation LIKELY (ELG-5 (WISEA J120432.28+763304.8))'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-13'
summary: 'ELG-5 (WISEA J120432.28+763304.8): natural explanation LIKELY in a frozen-battery scorecard of the 24 infrared-excess technosignature-framed claims of December 2026. Group D, deblend impossible or unreliable.'
repo: https://github.com/rpinho/technosignature-claims-scorecard-2026
evidence:
- label: Data checked
  value: 'AllWISE photometry against a photosphere model; Legacy Surveys DR10 Tractor forced WISE photometry and residual images; AGN and hot-DOG colours; Gaia astrometry; NEOWISE; radio (NVSS, FIRST, VLASS, LoTSS-DR2, RACS); SIMBAD and catalogues'
- label: Frozen verdict
  value: 'natural explanation LIKELY (deciding test: Legacy deblend soft flag (f_star=0.00); Legacy deblend soft flag (non-PSF r<23 within 6.5": [''REX'', 1.55, 18.01], [''EXP'', 2.08, 107.15]))'
- label: Excess
  value: 'AllWISE chi W3 = 10.1, W4 = 6.4'
- label: Post-hoc deblend
  value: 'Group D, deblend impossible or unreliable: the star comes out 65% below its photosphere next to compact galaxies 1.6" and 2.1" away; the sum is fixed, the split is degenerate.'
---

## Findings
- This is one row of a scorecard of the 24 infrared-excess technosignature-framed claims found in public feeds, 1-13 December 2026, run through one battery frozen before any claim was looked at, with known debris disks, a hot dust-obscured galaxy and 20 plain stars as controls run first. Full table, code, amendments and two blind referee reports: https://github.com/rpinho/technosignature-claims-scorecard-2026 (DOI 10.5281/zenodo.25147066).
- Frozen verdict: **natural explanation LIKELY**.
- Post hoc (reported next to the frozen verdict, not replacing it): Group D, deblend impossible or unreliable: the star comes out 65% below its photosphere next to compact galaxies 1.6" and 2.1" away; the sum is fixed, the split is degenerate.
- What the verdicts mean: NO EXCESS = no excess at the frozen 5-sigma threshold. SECURE or LIKELY = a contaminant test fired (LIKELY is a soft flag only; it does not mean a contaminant was shown). UNEXPLAINED by contamination = the excess is real and on the star as far as these data can tell; for a star, warm dust is the default explanation, and 5 of 6 known debris disks run as controls land there too. Unexplained is not debunked, and neither is artificial.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) did the analysis; a blind AI referee re-derived the numbers.
