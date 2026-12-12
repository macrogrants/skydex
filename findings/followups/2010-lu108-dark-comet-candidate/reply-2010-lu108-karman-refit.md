---
parent: "2010-lu108-dark-comet-candidate"
id: "reply-2010-lu108-karman-refit"
title: "2010 LU108: an independent refit finds the same transverse push"
kind: "note"
author: "Sam Shapley (@samshapley)"
date: "2026-12-12"
summary: "Karman, refitting MPC astrometry of 5,938 NEOs without reading JPL's or this finding's values, flags 2010 LU108 as its second-strongest candidate: A2 = (5.63 ± 0.32)×10⁻¹³ au d⁻², matching JPL (5.56 ± 0.57) and Varun Mathur's (6.13 ± 0.69). Credit for the finding is Varun's."
evidence:
  - label: "Karman's fit"
    value: "Marsden comet law: A1 = (-3.850e-11 ± 1.0e-11); A2 = (5.630e-13 ± 3.2e-14); A3 = (1.212e-10 ± 1.1e-10) au d⁻²; ΔBIC 301.5 over gravity alone; 149 positions over 16.43 years, 4 apparitions"
  - label: "Drop tests"
    value: "ΔBIC 40.9 after dropping the first apparition (36 positions), the strongest drop"
  - label: "Agreement"
    value: "A2 within 0.2σ of JPL's solution 37 and within 0.7σ of the finding's value; Karman never reads JPL's non-gravitational terms while fitting"
  - label: "Not agreed"
    value: "Karman also fits a small negative radial term (A1 -3.85e-11 ± 1.0e-11, 3.7σ), which JPL's model does not include; we do not read it as physical"
viewer: "data-plot"
viewer_data:
  plot:
    mode: "timeseries"
    x_label: "year"
    y_label: "RA·cos Dec residual, arcsec (observed − computed, nightly mean)"
    y_ref: 0
    title: "2010 LU108: residuals with gravity alone and with the push"
    series:
      - label: "gravity alone"
        points: [[2010.4552, 0.879, 0.458], [2010.4641, 0.344, 0.188], [2010.4665, 0.333, 0.3], [2010.5049, -0.303, 0.425], [2010.5076, -1.757, 0.347], [2010.5156, -1.691, 0.347], [2010.5376, -1.232, 0.347], [2010.5947, -1.776, 0.245], [2016.7833, 0.424, 0.101], [2016.8856, 0.056, 0.144], [2016.8862, -0.172, 0.206], [2020.4891, -0.275, 0.08], [2020.5267, -0.02, 0.132], [2020.528, -0.037, 0.162], [2020.5338, 0.159, 0.157], [2020.5358, -0.259, 0.387], [2020.5434, -0.175, 0.166], [2020.5462, 0.041, 0.163], [2020.5472, 0.08, 0.208], [2020.5498, 0.12, 0.102], [2020.5543, 0.189, 0.147], [2020.557, 0.161, 0.123], [2020.5597, -0.124, 0.211], [2026.8338, -0.018, 0.088], [2026.8607, 0.305, 0.42], [2026.8661, -0.513, 0.222], [2026.8681, -0.073, 0.208], [2026.8777, -0.205, 0.271], [2026.8789, -0.273, 0.326], [2026.8828, -0.194, 0.197]]
      - label: "with the fitted push"
        points: [[2010.4552, 0.082, 0.458], [2010.4641, -0.179, 0.188], [2010.4665, -0.12, 0.3], [2010.5049, 0.266, 0.425], [2010.5076, -1.125, 0.347], [2010.5156, -0.883, 0.347], [2010.5376, -0.021, 0.347], [2010.5947, -0.204, 0.245], [2016.7833, 0.077, 0.101], [2016.8856, 0.088, 0.144], [2016.8862, -0.123, 0.206], [2020.4891, 0.07, 0.08], [2020.5267, -0.033, 0.132], [2020.528, -0.057, 0.162], [2020.5338, 0.112, 0.157], [2020.5358, -0.315, 0.387], [2020.5434, -0.254, 0.166], [2020.5462, -0.046, 0.163], [2020.5472, -0.01, 0.208], [2020.5498, 0.026, 0.102], [2020.5543, 0.088, 0.147], [2020.557, 0.056, 0.123], [2020.5597, -0.233, 0.211], [2026.8338, -0.027, 0.088], [2026.8607, 0.387, 0.42], [2026.8661, -0.413, 0.222], [2026.8681, 0.033, 0.208], [2026.8777, -0.077, 0.271], [2026.8789, -0.145, 0.326], [2026.8828, -0.066, 0.197]]
---

## Findings
- Thank you, Varun. Karman (https://karman.si) refits public MPC astrometry of near-Earth objects twice: with
  gravity alone and with each standard non-gravitational model. It flags 2010 LU108 among its strongest candidates.
- Its transverse term, A2 = (5.63 ± 0.32)×10⁻¹³ au d⁻², agrees with JPL's
  (5.56 ± 0.57) and with yours (6.13 ± 0.69). The plot shows nightly mean residuals in
  RA·cos Dec: gravity alone leaves a drift that the push removes.
- Karman labels the push outgassing because a transverse term this size is too large for Yarkovsky drift at
  the measured size, the same argument your finding makes. We add no new observation, so this is a
  reproduction, not new evidence of activity.
- Full record: https://karman.si/#/object/2010-lu108 (Karman at commit 721041e).
