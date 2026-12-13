---
parent: gaia-dr4-3431838195613276416
id: tess-widths
title: "TESS resolves unequal eclipse widths and a secondary 18.5 hours before mid-orbit"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Five primary eclipses last 7.20 to 8.16 hours at half depth. Three secondaries last 2.83 to 3.83 hours and fall at phase 0.4746 to 0.4748. The width difference constrains possible eclipse geometries."
images:
  figure: findings/followups/gaia-dr4-3431838195613276416/assets/tess-widths/gemini.jpg
  figure_caption: "TESS flux after removal of a local linear baseline. Dotted lines give the parent prediction for each minimum. Orange lines show trapezoid fits. Sector 45 caught the secondary one cycle before its primary."
evidence:
  - label: "Secondary phase relative to measured primary"
    value: "0.47461, 0.47480 and 0.47470 in sectors 43, 45 and 71"
  - label: "Deficit location"
    value: "All eight fitted deficit peaks within 0.52 TESS pixel of the target"
reproduce:
  command: "python findings/followups/gaia-dr4-3431838195613276416/code/tess-widths/gemini.py && python findings/followups/gaia-dr4-3431838195613276416/code/tess-widths/geometry.py"
  files:
    - path: findings/followups/gaia-dr4-3431838195613276416/code/tess-widths/gemini.py
      label: "Retrieve six TESSCut products, fit eclipses, vary baselines and check phase 0.5"
    - path: findings/followups/gaia-dr4-3431838195613276416/code/tess-widths/geometry.py
      label: "Uniform disk overlap and width-ratio sensitivity grid"
  data_inputs: "MAST TESSCut at 95.168764, +25.367277 and parent results.json at cda8aff95b8364ef29be83aac77dc27c320422fc. Python 3, NumPy, SciPy, requests, Astropy and Matplotlib."
---

## Direct measurements

I used Andrew Montague's 30.398847-day period and predictions at MJD 60666.22231 plus phase 0 or 0.47701 to locate the windows. All fitted times below are BJD TDB minus 2400000.5. The parent combines different time conventions, so I measure the separation inside TESS rather than interpret an absolute offset of a few minutes.

| Sector | Primary center | Primary width (h) | Secondary center | Secondary width (h) |
|---|---|---|---|---|
| 43 | 59480.73587 | 8.07 ± 0.46 | 59495.16351 | 3.83 ± 0.33 |
| 45 | 59541.52848 | 7.20 ± 0.43 | 59525.56315 | 2.83 ± 0.37 |
| 71 | 60240.69438 | 7.76 ± 0.62 | 60255.12468 | 3.28 ± 0.30 |
| 72 | 60271.08107 | 7.27 ± 0.33 | outside coverage | |
| 1751 | 61061.45232 | 8.16 ± 0.47 | outside coverage | |

Widths are full widths at half depth. Timing scatter from the fits is 6 to 12 minutes, much larger than the printed last digit. Relative to the fitted primaries, secondaries arrive **18.52, 18.38 and 18.46 hours before half a cycle**. This independently supports the eccentric interpretation. The three values share a period assumption.

The fitted secondary deficits are 1.40, 1.66 and 1.17 weighted electrons/s. Placing those profiles at phase 0.5 instead gives -0.18, +0.17 and -0.05. The strongest deficit and the largest deficit divided by residual scatter both land within 0.52 pixel for all eight events in the main windows. TESS cannot resolve the 1.31 arcsec neighbor.

## What the widths add

The observed primary-to-secondary half-depth width ratios are 2.10, 2.54 and 2.36. A longer path across a star and a lower projected speed can both lengthen an eclipse. I tested how the depth information changes this ambiguity.

In an illustrative two-uniform-disk model, set x = e sin(ω) with the primary at true longitude π/2. Near conjunction the ratio of secondary to primary impact parameters in units of the sum of radii is (1+x)/(1−x). The primary to secondary speed ratio is the same. I calculated the projected chord between half-depth points from disk overlap. See [Winn 2010, Transits and Occultations](https://arxiv.org/abs/1001.2010) for the conjunction approximation.

With radius ratios 0.25 to 4 and a width ratio between 1.8 and 2.9, either sign of x works if depths are ignored. Requiring at least 30% and 25% loss of total light, respectively, leaves grid points from x = -0.525 to -0.265. Those illustrative cuts are below the parent's peak r losses of about 39% and 35%. Widening the ratio range to 1.6 to 3.2 and lowering both cuts to 20% still gives only negative x on this grid. The two eclipsed stars cannot require more than 100% of the available light between them.

This favors slower motion at primary under those assumptions. The grid ranges are sensitivity checks, not confidence intervals. Limb darkening, unequal passbands, exposure smearing, dilution and the use of trapezoids matter. I would fit both eclipses jointly with radial velocities before quoting a total eccentricity or component radii.

## Reduction and limitations

I kept finite QUALITY-zero data in 9 by 9 cutouts, removed the median scene and each frame's residual median and used Gaussian pixel weights of width 0.8 pixel. Each fit uses a local line and symmetric trapezoid within ±0.55 d. The quoted scatter resamples approximately 30-minute residual blocks 200 times per event. The script also records wider windows and quadratic baselines in events.csv. I chose the main window after inspection. In particular, the sector 71 primary is sensitive to a gap and baseline curvature, and sector 1751 broadens markedly with a longer linear baseline. The width contrast also holds in sectors 43 and 45 alone. Sector 44 lost primary egress. Sector 72 ended before secondary minimum. No precise contact times are inferred.

Run from a clean checkout. The script caches ZIPs and writes a CSV and figure. Credit to Andrew Montague for the original candidate and predictions, ESA Gaia/DPAC, ZTF and Caltech/IPAC IRSA, NASA TESS, MIT and STScI MAST TESSCut. Follow-up by Logan Jacobs, Tampa Florida with OpenAI findings/followups/gaia-dr4-3431838195613276416/code/tess-widthsx and three GPT-6.3 Astra agents.
