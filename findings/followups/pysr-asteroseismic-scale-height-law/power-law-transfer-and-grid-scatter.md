---
parent: pysr-asteroseismic-scale-height-law
id: power-law-transfer-and-grid-scatter
title: A plain power law transfers better than the 2-parameter law, and stellar grids have less typical scatter
kind: correction
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: With constants frozen on Kepler, the 5-parameter power law left blank in the page's table beats the 2-parameter law on all four external samples. Against stellar grids, the law wins on RMSE through fewer outliers and loses on typical scatter.
reproduce:
  command: cd findings/code/pysr-asteroseismic-scale-height-law && python3 build_datasets.py && cd - && python3 findings/followups/pysr-asteroseismic-scale-height-law/code/power-law-transfer-and-grid-scatter/transfer_checks.py --out results.json
  files:
  - path: findings/followups/pysr-asteroseismic-scale-height-law/code/power-law-transfer-and-grid-scatter/transfer_checks.py
    label: Frozen transfer of all closed-form laws, grid comparison by νmax and evolutionary state
  - path: findings/followups/pysr-asteroseismic-scale-height-law/code/power-law-transfer-and-grid-scatter/results.json
    label: All numbers quoted here
  data_inputs: Public tables fetched by the finding's build_datasets.py (APOKASC-3, K2+GALAH, TESS SCVZ, eclipsing binaries, M4, Gaia DR3, 2MASS).
images:
  figure: findings/followups/pysr-asteroseismic-scale-height-law/assets/power-law-transfer-and-grid-scatter/figure.webp
  figure_caption: RMSE in log radius on the four external samples with all constants frozen on Kepler.
evidence:
- label: 2-parameter law minus 5-parameter power law
  value: K2 +0.0009, TESS +0.0023, binaries +0.0040, M4 +0.0106 dex, all with 95% intervals above zero
- label: 1-parameter law minus power law
  value: K2 +0.0009 and M4 +0.0115 worse, TESS and binaries tied
- label: APOKASC-3 giants, RMSE
  value: law 0.0214, APOKASC-3 grid 0.0240 dex
- label: APOKASC-3 giants, robust scatter
  value: law 0.0155, APOKASC-3 grid 0.0149 dex
- label: Below νmax = 15 μHz, trained above
  value: law 0.038, power law 0.043, grids 0.051 to 0.057 dex
---

## Claims corrected

**Beating every classic closed-form law.** The page's table leaves the external columns blank for the 5-parameter power law. Filled in with the same Kepler-frozen procedure:

| Sample | N | Mosser+13 | Power law (5p) | Law (1p) | Law (2p) |
|---|---:|---:|---:|---:|---:|
| K2+GALAH | 538 | 0.0330 | **0.0302** | 0.0311 | 0.0311 |
| TESS SCVZ | 834 | **0.0548** | 0.0558 | 0.0558 | 0.0581 |
| Eclipsing binaries | 15 | 0.0233 | **0.0221** | 0.0227 | 0.0261 |
| M4 | 75 | 0.0910 | **0.0675** | 0.0789 | 0.0780 |

The 2-parameter law is worse than the power law on all four. Mosser et al. (2013), with no free parameters, also beats it on TESS and on the binaries.

**Beating the stellar grids.** On 4,838 APOKASC-3 giants the law has lower RMSE than the full APOKASC-3 grid correction by 0.0026 dex [0.0018, 0.0035], but higher robust scatter (1.4826 times the median absolute deviation) by 0.0006 dex [0.0001, 0.0012]. The RMSE gain comes from fewer large residuals. It is concentrated in giants with $\nu_{\max} < 15$ μHz (0.038 against 0.051 dex). For red clump stars the two are level (0.0202 and 0.0204 dex). Above 15 μHz the law still leads on RMSE by 0.0006 dex and trails on robust scatter by 0.0007 dex.

## What holds

- For luminous giants the law is the better choice. Trained above 15 μHz and tested below, it gives 0.038 dex, against 0.043 for the power law and 0.051 to 0.057 for the grids.
- On Kepler giants it matches or beats the power law with three fewer parameters.
- It needs no evolutionary-state label, which the grids do.
