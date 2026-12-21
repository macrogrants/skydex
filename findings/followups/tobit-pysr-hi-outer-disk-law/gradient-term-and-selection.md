---
parent: tobit-pysr-hi-outer-disk-law
id: gradient-term-and-selection
title: The ALFALFA and FASHI win is a mean offset that HI selection can produce
kind: correction
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: The law's lower RMSE on ALFALFA and FASHI comes from a smaller mean offset. Around the mean, a linear NUV−r and μ26 plane has less scatter on both surveys, and a mock with a linear truth and an HI flux limit gives the law the same kind of RMSE win.
reproduce:
  command: python3 findings/followups/tobit-pysr-hi-outer-disk-law/code/gradient-term-and-selection/transfer_checks.py --data-dir ./hi_law_data --out results.json
  files:
  - path: findings/followups/tobit-pysr-hi-outer-disk-law/code/gradient-term-and-selection/transfer_checks.py
    label: Offset and scatter split on ALFALFA and FASHI, gradient-term ablation, selection mock
  - path: findings/followups/tobit-pysr-hi-outer-disk-law/code/gradient-term-and-selection/results.json
    label: All numbers quoted here
  data_inputs: xGASS, ALFALFA a.100, FAST FASHI DR1, SGA-2020 and NASA-Sloan Atlas files used by the finding's reproduce_hi_law.py.
images:
  figure: findings/followups/tobit-pysr-hi-outer-disk-law/assets/gradient-term-and-selection/figure.webp
  figure_caption: Law minus linear plane, both frozen on xGASS. RMSE favors the law, scatter about the mean favors the linear plane. The mock uses a linear truth with an HI flux limit.
evidence:
- label: Mean offset on ALFALFA and FASHI
  value: law +0.134 and +0.134 dex, linear plane +0.180 and +0.176
- label: Scatter about the mean, law minus linear
  value: ALFALFA +0.0152 [+0.0134, +0.0170], FASHI +0.0111 [+0.0071, +0.0155] dex
- label: RMSE, law minus linear
  value: ALFALFA −0.0083, FASHI −0.0068 dex
- label: Mock with linear truth and flux limit
  value: RMSE −0.022 to −0.028, scatter +0.002 dex
- label: xGASS, law against linear with gradient fixed at 1
  value: ΔNLL −3.6 of 448
---

## Claim corrected

The page calls the frozen transfer to ALFALFA and FASHI the decisive evidence for the nonlinear term. Both surveys detect galaxies by their HI, so at fixed optical properties they contain the gas-rich ones. Every relation fitted to xGASS then predicts too little gas, and the RMSE rewards whichever relation happens to predict more.

| Frozen on xGASS | ALFALFA RMSE | Offset | Scatter | FASHI RMSE | Offset | Scatter |
|---|---:|---:|---:|---:|---:|---:|
| Law (2p) | **0.329** | +0.134 | 0.300 | **0.382** | +0.134 | 0.358 |
| Linear NUV−r, μ26 | 0.337 | +0.180 | **0.285** | 0.389 | +0.176 | **0.347** |
| Linear plus gradient | 0.346 | +0.175 | 0.299 | 0.403 | +0.176 | 0.363 |

After removing one offset per survey, the linear plane without the size gradient has less scatter than the law on both. Against the 5-parameter plane used on the page, the law is slightly worse on ALFALFA (+0.0016 dex) and slightly better on FASHI (−0.0047 [−0.0084, −0.0007]).

**Mock.** HI masses were drawn from the 5-parameter linear plane for optical galaxies with NSA redshifts and then cut at an ALFALFA-like flux limit. The nonlinear term is absent from this mock, yet the law wins on RMSE by 0.022 to 0.028 dex against the linear plane and by 0.008 to 0.009 dex against the 5-parameter plane that generated the data. An RMSE win on an HI-selected survey is therefore not evidence for the nonlinear term. The flux limit is a simple one and ignores line width.

**The gradient term.** The 5-parameter plane was a weak comparison because its $g$ to $z$ size gradient does not transfer. Adding the gradient raises the scatter of the linear plane from 0.285 to 0.299 dex on ALFALFA and from 0.347 to 0.363 on FASHI. Using only ALFALFA galaxies imaged with DECam gives the same result.

## What holds

- On xGASS, which is selected by stellar mass, the law still beats Catinella et al. (2018) by ΔBIC −165. Most of that comes from using outer-disk surface brightness, since the linear plane with μ26 is already ahead by −128.
- The law and the 5-parameter plane remain tied on xGASS, as the page says.
- With the current script and catalogs the external samples have 10,961 and 1,344 galaxies instead of the published 10,452 and 1,101. The comparisons keep the same sign and similar size.

A mass-selected survey with many more red galaxies, or a fit that models the HI flux limit, is needed to test the nonlinear term.
