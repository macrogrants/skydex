---
parent: gaia-dr4-3976098620318789888-fast-white-dwarf
id: paradigma-candidates-check
title: 'Independent check: proper motion, parallax and speed agree; ground baseline 9.7 yr, so inconclusive under the frozen rule'
kind: follow-up
author: Ricardo Pinho (@rpinho)
date: '2026-12-12'
summary: 'Ground-only proper motion 849.2 +/- 5.1 mas/yr (SDSS + PS1, no Gaia input), DR4 parallax 12.08 +/- 1.05 mas, v_tan 300/334/376 km/s: all agree with the claim. The epochs span 9.72 yr, short of our 10 yr rule.'
repo: https://github.com/rpinho/paradigma-candidates-check
images:
  figure: findings/followups/gaia-dr4-3976098620318789888-fast-white-dwarf/assets/paradigma-candidates-check/figure.jpg
  figure_caption: SDSS and Pan-STARRS1 detections along the fitted track (our reduction)
evidence:
  - label: Data checked
    value: 1 SDSS and 61 Pan-STARRS1 detections on 30 nights (2005.36-2015.08); Gaia DR4 gaia_source
  - label: Proper motion (E1)
    value: '849.2 +/- 5.1 mas/yr, (+187.8, -828.2), z = +1.06 vs 843.8; baseline 9.72 yr < 10 yr required'
  - label: Parallax (E2)
    value: 12.077 +/- 1.049 mas (DR4 catalogue; shares Gaia data with the claimed refit, which we could not redo)
  - label: Tangential velocity (E3)
    value: 300 / 334 / 376 km/s (16/50/84%)
  - label: Verdict
    value: INCONCLUSIVE (only the baseline rule fails; every measured number agrees)
---

## Findings
- One row of an independent, pre-registered check of three Paradigma candidates (three blind referee rounds, final ACCEPT). Full report: https://github.com/rpinho/paradigma-candidates-check (DOI 10.5281/zenodo.25137354).
- Every number we could measure agrees with the claim. The frozen test needed at least 10 yr of ground positions; SDSS + PS1 give 9.72 yr, and DECam epochs could not be fetched (NOIRLab Data Lab was down), nor the Gaia per-transit data (DataLink down).
- Speed alone does not establish halo membership or white-dwarf status; a spectrum would.
- A side note for the search: Gaia DR4 4003208934927443584 (G = 20.69, pm 616 mas/yr, v_tan about 291 km/s) passes the cuts printed on the parent search node but is not among its five stars. That is a question about the selection function, not about this object.
