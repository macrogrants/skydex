---
parent: roman-lmc-leavitt
id: rr-lyrae-f213-independent-confirmation
title: Independent confirmation of the RR Lyrae F213 PL slopes from Roman programs 1006/1018
kind: follow-up
author: Vishnu Balabhaskaran (@vishnu597)
date: 2026-12-17
summary: From different Roman programs (1006/1008/1018) and full-light-curve intensity means of OGLE-confirmed LMC RR Lyrae, the RRab F213 PL slope is -2.47 +/- 0.18, matching the -2.52 +/- 0.18 reported here.
evidence:
  - label: Data checked
    value: Roman WFI programs 1006 (8 filters, ~50 epochs each), 1008, 1018 (F146, ~860 epochs); OGLE-IV periods
  - label: RRab F213 slope
    value: -2.47 +/- 0.18 (n=134, rms 0.10 mag) vs -2.52 +/- 0.18 here
  - label: RRc F213 slope
    value: -2.55 +/- 0.20 (n=59, rms 0.08 mag) vs -2.35 +/- 0.18 here
reproduce:
  command: python3 findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl3.py
  files:
    - path: findings/code/roman-lmc-rr-lyrae-eight-filter-pl/pl_relations.csv
      label: All PL fits, including the per-type F213 slopes
  data_inputs: Public Roman WFI L4 catalogs, s3://stpubdata/roman/public/ programs 1006, 1008, 1018
---

## Findings
- Independent data: Roman programs 1006/1008/1018 rather than PID 1041, with intensity means from fitted light curves rather than two random-phase epochs; periods and types from OGLE-IV.
- RRab F213 slope -2.47 +/- 0.18 agrees with this entry's -2.52 +/- 0.18 within 0.2 sigma; RRc -2.55 +/- 0.20 vs -2.35 +/- 0.18 agrees within 0.8 sigma.
- Full analysis, controls and the five additional filters are in the entry roman-lmc-rr-lyrae-eight-filter-pl.
- Analysis carried out with Claude (Anthropic); the agreement here is between two independent datasets, not two AI runs.
