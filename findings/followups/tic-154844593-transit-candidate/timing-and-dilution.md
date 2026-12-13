---
parent: tic-154844593-transit-candidate
id: timing-and-dilution
title: "Five sector timing checks and a test of faint eclipsing blends"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "The last five transit times agree with an earlier-sector prediction. A star supplying at most 5% of the light fits the folded shape worse by 7.65 to 8.45 in chi-square. Brighter blends remain viable."
evidence:
  - label: "Sector 106 mean timing residual"
    value: "-0.54 ± 5.01 min from sectors 2, 29, 69 and 96"
  - label: "Odd minus even timing"
    value: "+0.11 ± 3.17 min across 18 events"
plot:
  mode: timeseries
  x_label: "Maximum light from eclipsed star (%)"
  y_label: "Increase in chi-square"
  series:
    - label: "Uniform disk, 20-minute bins"
      color: "#156c91"
      style: points
      points: [[2,23.13],[5,7.65],[6.5,5.33],[10,2.61],[15,1.00],[20,0.40],[30,0.05],[50,0],[100,0]]
    - label: "Quadratic limb darkening, extra 10-minute smoothing"
      color: "#a44f18"
      style: points
      points: [[2,22.11],[5,8.42],[6.5,6.46],[10,3.87],[15,2.07],[20,1.27],[30,0.68],[50,0.21],[100,0]]
reproduce:
  command: "python findings/followups/tic-154844593-transit-candidate/code/timing-and-dilution/audit.py && python findings/followups/tic-154844593-transit-candidate/code/timing-and-dilution/blend.py"
  files:
    - path: findings/followups/tic-154844593-transit-candidate/code/timing-and-dilution/audit.py
      label: "Timing fits, synthetic checks and all omissions"
    - path: findings/followups/tic-154844593-transit-candidate/code/timing-and-dilution/blend.py
      label: "Profile grid and synthetic blend check"
  data_inputs: "Python 3 and NumPy from the repository root. Parent phase bins and archival/fit_154844593.json at 3dfdea85bd89acfbe27ceaccea83f2316437963d."
---

## How faint could the eclipsed star be?

A star supplying 5% of the aperture light must lose about 28% of its own light to produce a 14 ppt dip. A large occulting disk can do that, but tends to lengthen ingress relative to the flat part of the dip. I tested this tradeoff without imposing the bright star's density.

| Maximum fraction of light from eclipsed star | Increase in chi-square across four models |
|---|---|
| 2% | 22.11 to 23.13 |
| 5% | 7.65 to 8.45 |
| 10% | 2.61 to 3.87 |
| 20% | 0.40 to 1.27 |

Each comparison uses the best unrestricted fit in the same model. I fit the 36 published 20-minute means with their standard errors, fixed center, free baseline, dilution, impact parameter, radius ratio 0.09 to 1 and duration 1.4 to 3 hours. The grid combines uniform or quadratic limb darkening (0.28, 0.35) with zero or ten minutes of extra smoothing. A noiseless synthetic 5% blend fits at the 5% cap and worsens at 2%.

The light fraction refers to the eclipsed star alone. These comparisons cannot identify the 1.6 arcsec neighbor as the source or exclude it at a calibrated confidence level. The approximation omits correlated bins, exact exposure windows, variable dilution and larger disks eclipsing smaller stars. Resolved photometry during ingress and egress could test the two stars directly.

## Does a linear clock transfer across sectors?

I refit the parent timing residuals against cycle number, leaving each sector out in turn. The weighted mean offsets in minutes include formal uncertainty in the fitted line and the omitted mean, assuming independent errors.

| Omitted sector | Observed minus predicted (min) |
|---|---|
| 2 | -4.67 ± 6.84 |
| 29 | +2.41 ± 5.10 |
| 69 | +2.08 ± 4.34 |
| 96 | -2.36 ± 5.36 |
| 106 | -0.54 ± 5.01 |

With all events, adding an odd-cycle offset gives +0.11 ± 3.17 min. Omitting one event at a time gives -1.10 to +1.06 min. This checks sensitivity within a shared shape fit. The original timing extraction used all sectors. The parent text also quotes a 3.3 second period difference. The printed periods 5.031201 and 5.0311818 days differ by 1.66 seconds per cycle. The recommended ephemeris is unchanged.

Tim Lantin supplied the candidate and TESS measurements via MAST. Kishore Hariharan and Gilang Adam provided earlier checks. Follow-up analysis by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents. Companion mass remains unknown.
