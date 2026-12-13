---
parent: hestia-anomalous-ir-excess-k-dwarfs
id: technosignature-claims-scorecard-hestia-1
title: 'Technosignature claims scorecard: natural explanation LIKELY (Hestia-1 (Gaia DR3 3185534744745265536))'
kind: audit
author: Ricardo Pinho (@rpinho)
date: '2026-12-13'
summary: 'Hestia-1 (Gaia DR3 3185534744745265536): natural explanation LIKELY in a frozen-battery scorecard of the 24 infrared-excess technosignature-framed claims of December 2026.'
repo: https://github.com/rpinho/technosignature-claims-scorecard-2026
evidence:
- label: Data checked
  value: 'AllWISE photometry against a photosphere model; Legacy Surveys DR10 Tractor forced WISE photometry and residual images; AGN and hot-DOG colours; Gaia astrometry; NEOWISE; radio (NVSS, FIRST, VLASS, LoTSS-DR2, RACS); SIMBAD and catalogues'
- label: Frozen verdict
  value: 'natural explanation LIKELY (deciding test: AllWISE quality flags (cc=00,ext=0,nb=2,ph=AAAB))'
- label: Excess
  value: 'AllWISE chi W3 = 23.3, W4 = 4.4'
- label: Post-hoc deblend
  value: 'Group E2, excess on the star but shared with a W3 neighbour within 7" (on-star chi 44, f_star 0.65; the neighbour 5.4" away is the brighter star TYC 5314-1934-1, W3 S/N 47). Saturated in Legacy optical. Its finder favours natural dust.'
- label: NEOWISE (informational)
  value: 'Too few matched NEOWISE visits for a light curve.'
---

## Findings
- This is one row of a scorecard of the 24 infrared-excess technosignature-framed claims found in public feeds, 1-13 December 2026, run through one battery frozen before any claim was looked at, with known debris disks, a hot dust-obscured galaxy and 20 plain stars as controls run first. Full table, code, amendments and two blind referee reports: https://github.com/rpinho/technosignature-claims-scorecard-2026 (DOI 10.5281/zenodo.25147066).
- Frozen verdict: **natural explanation LIKELY**.
- Post hoc (reported next to the frozen verdict, not replacing it): Group E2, excess on the star but shared with a W3 neighbour within 7" (on-star chi 44, f_star 0.65; the neighbour 5.4" away is the brighter star TYC 5314-1934-1, W3 S/N 47). Saturated in Legacy optical. Its finder favours natural dust.
- What the verdicts mean: NO EXCESS = no excess at the frozen 5-sigma threshold. SECURE or LIKELY = a contaminant test fired (LIKELY is a soft flag only; it does not mean a contaminant was shown). UNEXPLAINED by contamination = the excess is real and on the star as far as these data can tell; for a star, warm dust is the default explanation, and 5 of 6 known debris disks run as controls land there too. Unexplained is not debunked, and neither is artificial.
- Not peer-reviewed. Ricardo Pinho directed the work; AI agents (Claude) did the analysis; a blind AI referee re-derived the numbers.
