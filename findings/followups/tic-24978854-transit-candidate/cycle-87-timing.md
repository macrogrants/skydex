---
parent: tic-24978854-transit-candidate
id: cycle-87-timing
title: "One high-background transit drives much of the odd-even timing difference"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Cycle 87 is 11 minutes late in TESS QLP, with the highest background of ten usable sector 97 events. Omitting it reduces the fitted odd-even offset from 5.27 to 2.50 minutes. The cause remains open."
evidence:
  - label: "Linear timing chi-square"
    value: "38.09 for 16 degrees of freedom with all data, 10.72 for 15 without cycle 87"
  - label: "Cycle 87 local noise test"
    value: "668 of 10,000 nominal-depth simulations miss by at least 11 minutes in either direction"
images:
  figure: findings/followups/tic-24978854-transit-candidate/assets/cycle-87-timing/cycle87.png
  figure_caption: "Two reductions of the same TESS exposures and 80 off-event injections. The histogram samples sector-wide noise, which understates the noise near cycle 87."
reproduce:
  command: "python findings/followups/tic-24978854-transit-candidate/code/cycle-87-timing/audit.py && python findings/followups/tic-24978854-transit-candidate/code/cycle-87-timing/qlp.py"
  files:
    - path: findings/followups/tic-24978854-transit-candidate/code/cycle-87-timing/audit.py
      label: "Linear and alternating fits with every single event and sector omission"
    - path: findings/followups/tic-24978854-transit-candidate/code/cycle-87-timing/qlp.py
      label: "Fetch and verify sector 97, measure times, inject controls and resample event residuals"
  data_inputs: "Parent archival/fit_24978854.json at 3dfdea85bd89acfbe27ceaccea83f2316437963d and MAST MIT QLP sector 97 v01. Python 3, NumPy, Astropy and Matplotlib."
---

## Which transit matters most?

I kept all 18 accepted times from Tim Lantin's fit and jointly fit a line and an odd-cycle offset to the published residuals. The odd-minus-even term is +5.27 ± 2.57 minutes. Removing each event in turn gives +4.55 to +6.00 minutes except for cycle 87, where it falls to +2.50 ± 1.78 minutes. Omitting all of sector 97 gives +2.57 ± 3.40 minutes. Errors use the formal covariance multiplied in standard deviation by the larger of one and the square root of the linear reduced chi-square.

A prediction check gives mixed results. With each sector omitted from the timing fit, the unweighted RMS errors in minutes are as follows.

| Sector | Linear clock | With alternation |
|---|---|---|
| 30 | 8.25 | 16.95 |
| 97 | 4.55 | 3.95 |
| 108 | 3.25 | 5.43 |

Sector 30 requires a long extrapolation. The original template used all sectors. Omissions measure sensitivity and do not justify dropping a real event.

## Checking cycle 87 in QLP

The prediction is BTJD 3947.4638333 using 3571.8878 + 87 × 4.3169659. With QUALITY zero, a 120.6-minute trapezoid, free depth and a local linear baseline over ten hours, the delay is +11 minutes in DET_FLUX, +11.5 in SAP and the small aperture, and +8 in the large aperture. A quadratic baseline gives +11 in DET_FLUX. These share exposures.

Among ten usable sector 97 events, cycle 87 has the highest median SAP_BKG (150,001 versus 19,595 to 53,530 elsewhere) and the largest residual RMS (20.18 ppt). In 80 off-event windows, 70 injected delays of 12 minutes came back within five minutes and two zero-delay injections missed by at least 12 minutes. Those windows poorly represent this event.

I therefore resampled cycle 87's own residuals in circular blocks of six cadences and added centered transits. Absolute errors reached 11 minutes in 668 of 10,000 trials at 22.3 ppt and 245 of 10,000 at the fitted 28.24 ppt. The event was selected after inspection. These frequencies depend on depth, block length and shape, and are not false-alarm probabilities. The background coincidence cannot establish causation.

A useful next test would time consecutive odd and even events with low background and an independently measured baseline. The current data do not establish a doubled period, spot crossing or companion mass.

Run from a clean checkout. The second script writes a FITS file, four CSV tables and a PNG in the working directory. Credit to Tim Lantin for the candidate and timings, NASA TESS, MIT QLP and STScI MAST for photometry, and Kishore Hariharan and Gilang Adam for earlier analyses. Follow-up by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents.
