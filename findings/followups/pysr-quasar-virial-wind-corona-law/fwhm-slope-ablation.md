---
parent: pysr-quasar-virial-wind-corona-law
id: fwhm-slope-ablation
title: The C IV width term does not improve predictions for unseen quasars
kind: correction
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: On the four holdouts (N = 1,512), replacing the C IV width-dependent slope with a constant slope changes pooled RMSE by 0.0000 ± 0.0009 dex with one fewer parameter. The gain over earlier relations comes from the emission-line strength term.
reproduce:
  command: sh findings/followups/pysr-quasar-virial-wind-corona-law/code/fwhm-slope-ablation/fetch_inputs.sh findings/code/pysr-quasar-virial-wind-corona-law/data && cd findings/code/pysr-quasar-virial-wind-corona-law && python3 fetch_catalogs.py && python3 build_and_benchmark.py && cd - && python3 findings/followups/pysr-quasar-virial-wind-corona-law/code/fwhm-slope-ablation/ablation_checks.py --code-dir findings/code/pysr-quasar-virial-wind-corona-law --out results.json
  files:
  - path: findings/followups/pysr-quasar-virial-wind-corona-law/code/fwhm-slope-ablation/ablation_checks.py
    label: Term-by-term ablation, sign-flip bootstrap and redshift drift
  - path: findings/followups/pysr-quasar-virial-wind-corona-law/code/fwhm-slope-ablation/fetch_inputs.sh
    label: Downloads six VizieR tables that the finding's scripts need
  - path: findings/followups/pysr-quasar-virial-wind-corona-law/code/fwhm-slope-ablation/results.json
    label: All numbers quoted here
  data_inputs: VizieR tables from Lusso+20, Bisogni+21, Timlin+20, Rivera+22, eFEDS (Liu+22) and Rakshit+20.
images:
  figure: findings/followups/pysr-quasar-virial-wind-corona-law/assets/fwhm-slope-ablation/figure.webp
  figure_caption: RMSE on the XMM training sample (5-fold) and on the four unseen samples for the full law, the same law with a constant slope, a 5-feature linear fit and the Lusso+20 relation.
evidence:
- label: Full law against constant slope, unseen quasars
  value: 0.0000 dex [−0.0019, +0.0018], N = 1,512
- label: Same comparison on XMM
  value: ΔBIC −23.3 for the full law
- label: Emission-line term made linear
  value: +0.0056 dex [+0.0041, +0.0071] on unseen quasars
- label: Width by luminosity interaction
  value: XMM −0.43 [−0.59, −0.28], four holdouts combined −0.29 ± 0.07
- label: Offset at z ≥ 2.1 with the law
  value: XMM +0.042 ± 0.010, Bisogni+21 +0.067 ± 0.017, eFEDS +0.137 ± 0.021 dex
---

## Claims corrected

**The headline term.** The page presents a slope that depends on C IV line width as the discovery. The published numbers are reproduced exactly, and the term is preferred on the XMM training sample (ΔBIC −23.3). It does not help on the four unseen samples. A 3-parameter version with a constant slope and the same emission-line term scores 0.2645 dex, the same as the full law. Allowing one constant offset per sample, the full law is ahead by 0.0013 dex [−0.0005, +0.0032].

**The sign flip in all four datasets.** Fitting each sample separately, the effect of line width changes sign with luminosity in XMM. In Chandra (Lusso+20) the interaction is significant, but the negative slope at high luminosity is not (−0.13 [−0.29, +0.06]). In Bisogni+21 the interaction is borderline (−0.24 [−0.46, −0.01]), and in eFEDS and Timlin+20 it is consistent with zero. All five samples have the same sign, and the four holdouts combined give −0.29 ± 0.07, so the interaction is probably real. A reversal of sign is shown only in XMM.

**The redshift drift.** The page credits the law with removing 40 to 100% of the $z \ge 2.1$ drift. The constant-slope version does as well (+0.036, −0.009, +0.056, +0.127 dex in XMM, Lusso+20 Chandra, Bisogni+21 and eFEDS, against +0.042, −0.004, +0.067, +0.137). The page's own Timlin+20 baseline also matches it in the first three. An offset of about 4σ or more remains in XMM, Bisogni+21 and eFEDS.

## What holds

The saturating emission-line term is the useful part. Making it linear costs 0.0056 dex on unseen quasars, and clipping extreme inputs to a linear fit recovers at most about half of the gain. A constant slope with this term is the simplest form tested that beats the Lusso+20, Timlin+20 and 5-feature linear relations on all four samples.
