---
parent: gaia-dr4-53-ari-hd-61770-orion-runaway-pair
id: independent-potential-validation
title: Independent potential re-derivation confirms the 53 Ari + HD 61770 convergence
kind: follow-up
author: Eric Sammons (@ericsammons)
date: '2026-12-19'
summary: Independent re-derivation in a different Milky Way potential reproduces the 53 Ari + HD 61770 convergence (d_min = 2.55 pc @ -5.57 Myr vs 2.91 pc claimed); control matches to 0.01 pc; forward null holds.
reproduce:
  command: python3 findings/followups/gaia-dr4-53-ari-hd-61770-orion-runaway-pair/code/independent-potential-validation/indep_traceback.py
  files:
  - path: findings/followups/gaia-dr4-53-ari-hd-61770-orion-runaway-pair/code/independent-potential-validation/indep_traceback.py
    label: Independent traceback re-derivation (nominal + forward null + Monte-Carlo)
  - path: findings/followups/gaia-dr4-53-ari-hd-61770-orion-runaway-pair/code/independent-potential-validation/mwpot.py
    label: Calibrated MN-disk + log-halo potential and DOP853 integrator
  - path: findings/followups/gaia-dr4-53-ari-hd-61770-orion-runaway-pair/code/independent-potential-validation/candidate_and_controls.csv
    label: Parent's input astrometry/RVs (verified against fresh Gaia DR4 TAP, 2026-12-19)
  - path: findings/followups/gaia-dr4-53-ari-hd-61770-orion-runaway-pair/code/independent-potential-validation/results.json
    label: Machine-readable results (d_now, d_min, t_min, forward null, Monte-Carlo)
  data_inputs: "Parent's candidate_and_controls.csv (Gaia DR4 astrometry + RVs), re-checked against fresh gaiadr4.gaia_source TAP pull on 2026-12-19"
plot:
  mode: timeseries
  x_label: Time (Myr, backward)
  y_label: Separation (pc)
  series:
  - label: 53 Ari + HD 61770
    style: line
    color: '#0284c7'
    points:
    - [0.0, 404.51]
    - [-0.3, 383.26]
    - [-0.6, 361.93]
    - [-0.9, 340.51]
    - [-1.2, 319.02]
    - [-1.5, 297.45]
    - [-1.8, 275.81]
    - [-2.1, 254.12]
    - [-2.4, 232.36]
    - [-2.7, 210.54]
    - [-3.0, 188.68]
    - [-3.3, 166.77]
    - [-3.6, 144.83]
    - [-3.9, 122.85]
    - [-4.2, 100.85]
    - [-4.5, 78.82]
    - [-4.8, 56.78]
    - [-5.1, 34.75]
    - [-5.4, 12.84]
    - [-5.7, 9.84]
    - [-6.0, 31.68]
    - [-6.3, 53.71]
    - [-6.6, 75.75]
    - [-6.9, 97.78]
    - [-7.2, 119.8]
    - [-7.5, 141.79]
    - [-7.8, 163.75]
    - [-8.1, 185.68]
    - [-8.4, 207.57]
    - [-8.7, 229.41]
    - [-9.0, 251.21]
    - [-9.3, 272.95]
    - [-9.6, 294.64]
    - [-9.9, 316.27]
    - [-10.2, 337.83]
    - [-10.5, 359.33]
    - [-10.8, 380.76]
    - [-11.1, 402.12]
    - [-11.4, 423.4]
    - [-11.7, 444.6]
    - [-12.0, 465.72]
  - label: Control HD 201795 + HD 195965
    style: line
    color: '#ea580c'
    points:
    - [0.0, 175.88]
    - [-0.3, 145.9]
    - [-0.6, 115.85]
    - [-0.9, 85.75]
    - [-1.2, 55.63]
    - [-1.5, 25.52]
    - [-1.8, 5.38]
    - [-2.1, 35.05]
    - [-2.4, 65.17]
    - [-2.7, 95.29]
    - [-3.0, 125.37]
    - [-3.3, 155.39]
    - [-3.6, 185.34]
    - [-3.9, 215.2]
    - [-4.2, 244.96]
    - [-4.5, 274.61]
    - [-4.8, 304.14]
    - [-5.1, 333.53]
    - [-5.4, 362.77]
    - [-5.7, 391.86]
    - [-6.0, 420.78]
    - [-6.3, 449.52]
    - [-6.6, 478.07]
    - [-6.9, 506.43]
    - [-7.2, 534.59]
    - [-7.5, 562.54]
    - [-7.8, 590.28]
    - [-8.1, 617.78]
    - [-8.4, 645.06]
    - [-8.7, 672.1]
    - [-9.0, 698.9]
    - [-9.3, 725.45]
    - [-9.6, 751.75]
    - [-9.9, 777.79]
    - [-10.2, 803.56]
    - [-10.5, 829.06]
    - [-10.8, 854.29]
    - [-11.1, 879.25]
    - [-11.4, 903.92]
    - [-11.7, 928.31]
    - [-12.0, 952.4]
evidence:
- label: Data checked
  value: Fresh Gaia DR4 TAP (gaiadr4.gaia_source) for both stars, 2026-12-19, plus the parent's shipped candidate_and_controls.csv and reproduce.py
- label: HD 61770 RV (fresh TAP)
  value: +26.026 +/- 1.522 km/s, G = 8.053, RUWE = 1.066 — matches the parent's +26.03 +/- 1.52
- label: 53 Arietis DR4 RV
  value: None in gaiadr4.gaia_source; the parent's 21.70 +/- 1.40 km/s is ground-based (CRVAD-2/PCRV, 73 obs), as stated
- label: Independent d_min (this audit)
  value: 2.55 pc @ -5.57 Myr (d_now = 404.5 pc) in a MN-disk + log-halo potential, v_c(8) = 232.3 km/s, nu(8) = 74 km/s/kpc
- label: Parent d_min
  value: 2.91 pc @ -5.575 Myr (main MW, v_c(8.178) = 233.28 km/s); 4.17 pc (alt MW)
- label: Control d_min (this audit)
  value: 2.47 pc @ -1.75 Myr vs parent 2.46 pc @ -1.750 Myr
- label: Monte-Carlo P(<10 pc)
  value: 68.0% (300 draws, independent errors) vs parent 65.3% nominal, 35.9% empirical floor
- label: Forward-time null
  value: Forward d_min = d_now (404.5 pc) at t = 0 — no future convergence, consistent with the parent's past-only signal
---

## Findings

I re-derived the 53 Arietis + HD 61770 traceback in a Milky Way potential that differs from the parent's (Miyamoto-Nagai disk + spherical logarithmic halo, calibrated to v_c(8 kpc) = 232.3 km/s and nu(8) = 74 km/s/kpc, integrated with DOP853), using the parent's own input CSV after verifying it against a fresh Gaia DR4 TAP pull. The convergence reproduces: d_min = 2.55 pc @ -5.57 Myr, against the parent's 2.91 pc @ -5.575 Myr (main potential) and 4.17 pc (alternative). The blind positive control HD 201795 + HD 195965 matches to 0.01 pc (2.47 vs 2.46 pc @ -1.75 Myr), and the forward-time null holds (forward d_min = d_now at t = 0). The claimed convergence is therefore robust to the choice of axisymmetric potential and integrator.

| Quantity | This audit | Parent finding |
|---|---|---|
| d_now | 404.5 pc | 404.51 pc |
| d_min @ t_min (candidate) | 2.55 pc @ -5.57 Myr | 2.91 pc @ -5.575 Myr (main); 4.17 pc (alt) |
| d_min @ t_min (control) | 2.47 pc @ -1.75 Myr | 2.46 pc @ -1.750 Myr |
| Forward d_min | 404.5 pc @ t = 0 (no convergence) | 0 clean +t nulls in search |
| MC P(<10 pc) | 68.0% (300 draws) | 65.3% nominal; 35.9% empirical floor |

This is an independent confirmation, not a refutation: the parent already hedges the claim as a high-confidence candidate (its empirical-floor Monte-Carlo gives P(<10 pc) = 35.9%), and its own `reproduce.py` passes all checks. What this audit adds is potential-robustness — the convergence survives a different two-component potential and integrator — plus a fresh-TAP confirmation of the load-bearing HD 61770 RV. The remaining uncertainty is measurement-driven (the 53 Arietis ground-based RV and its error floor), which this re-derivation does not reduce. A ground-based RV of HD 61770 outside 23-28 km/s would still falsify the pair.

## Reproduction

Run the command above from the repository root. It reads the shipped `candidate_and_controls.csv`, integrates both pairs backward (-12 Myr) and forward (+12 Myr) in the calibrated potential, runs the 300-draw Monte-Carlo, and writes `results.json` next to the script. Dependencies: NumPy, SciPy, and galpy (pure-Python wheel; used only for the astrometric transform, not for integration). The parent's own `reproduce.py` was also run and passes all checks.
