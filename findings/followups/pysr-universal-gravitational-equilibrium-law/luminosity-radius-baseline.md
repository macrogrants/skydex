---
parent: pysr-universal-gravitational-equilibrium-law
id: luminosity-radius-baseline
title: The σ(L, R_e) check repeats the original fit, and a quadratic baseline fits better within known classes
kind: correction
author: Joshua Wolk (@WoshuaJolk)
date: '2026-12-21'
summary: The page's non-circular σ(L, R_e) check is an algebraic copy of the original fit. Predicting σ from L and R_e directly, a 6-parameter quadratic beats the law by ΔBIC 125, while the law stays far better on object classes left out of the fit.
reproduce:
  command: python3 findings/code/pysr-universal-gravitational-equilibrium-law/fetch_data.py && python3 findings/followups/pysr-universal-gravitational-equilibrium-law/code/luminosity-radius-baseline/same_input_checks.py --data-dir findings/code/pysr-universal-gravitational-equilibrium-law/data --out results.json
  files:
  - path: findings/followups/pysr-universal-gravitational-equilibrium-law/code/luminosity-radius-baseline/same_input_checks.py
    label: Residual identity, σ from L and R_e baselines, free exponent by class, MaNGA comparison
  - path: findings/followups/pysr-universal-gravitational-equilibrium-law/code/luminosity-radius-baseline/results.json
    label: All numbers quoted here
  data_inputs: Norris et al. (2014), Zaritsky et al. (2006) and MaNGA DynPop tables downloaded by the finding's fetch_data.py.
images:
  figure: findings/followups/pysr-universal-gravitational-equilibrium-law/assets/luminosity-radius-baseline/figure.webp
  figure_caption: RMSE in velocity dispersion predicted from luminosity and radius, for random folds, for a whole object class left out, and for galaxy clusters.
evidence:
- label: Residual identity
  value: σ residual = −2/3 × R_e residual to 1e-15 for every object
- label: σ from L and R_e, 5-fold RMSE
  value: law 0.151 dex, 6-parameter quadratic 0.137, difference 0.014 [0.005, 0.022]
- label: One object class left out
  value: law 0.153 dex, quadratic 0.375, power law 0.277, L only 0.201
- label: 'Free exponent on σ (law: 0.5)'
  value: 0.87 or 0.34 for E/S0, 0.90 or 0.10 without star clusters, depending on the variable fitted
- label: MaNGA dark-matter fraction
  value: Spearman 0.29, R² = 0.21, N = 5,999
---

## Claims corrected

**The non-circular check.** The page lists $\sigma(L_V, R_e)$ as a non-circular test. Solving the same equation for $\sigma$ with the same constants gives a residual that is exactly $-2/3$ of the $R_e$ residual for each object. The quoted 0.1196 and 0.2634 dex are the earlier 0.179 and 0.395 dex times 2/3. They add no evidence.

**The BIC win over a 6-parameter surface.** The published fit predicts $R_e$ from $\sigma$ and $I_e$, and $I_e$ already contains $R_e^{-2}$. Refitting to predict $\sigma$ from $L$ and $R_e$ keeps the measured velocity on one side. A quadratic in $\log L$ and $\log R_e$ then beats the law by ΔBIC 125 and by 0.014 dex in 5-fold tests, mostly on dwarf spheroidals (0.209 against 0.278 dex). This quadratic has as many parameters as the Zaritsky et al. (2008) manifold but is not the same function.

**The meaning of the constants.** The exponent $\sqrt{\sigma}$ is not measured within any single class. Freed on E/S0 galaxies it is 0.87 when $R_e$ is fitted and 0.34 when $\sigma$ is fitted. Without star clusters it is 0.90 or 0.10. The value 0.5 is set by the offset between star clusters and galaxies. The match $2\pi G\Sigma_0 \approx a_0$ depends on choosing $\sigma_0 = 100$ km/s, since the same law gives 0.31 to 1.70 $\times 10^{-10}$ m s⁻² for $\sigma_0$ between 10 and 300 km/s.

**The MaNGA test.** The quoted significance reflects 5,999 galaxies. The predicted dark-matter fraction explains 21% of the variance in the dynamical models. The predicted mass-to-light ratio does better than $\sigma$ alone ($r = 0.60$ against 0.34).

## What holds

With a whole object class left out, the law has 0.153 dex error against 0.375 for the quadratic, 0.277 for a power law and 0.201 for luminosity alone. It is also the best of the four on galaxy clusters (0.263 against 0.591 for the quadratic). Two constants carrying over from star clusters to galaxy clusters is the real result here.
