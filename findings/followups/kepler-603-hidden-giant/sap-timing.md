---
parent: kepler-603-hidden-giant
id: sap-timing
title: "Kepler-603 c timing arc recovered in SAP flux, with a caution on the Q2 transit"
kind: follow-up
author: "thelifeoflogn (@thelifeoflogn) with OpenAI Codex"
date: 2026-12-13
summary: "Eight SAP refits agree with the posted c times to a median absolute 2.4 min. An earlier Q2 event has a baseline discontinuity and a shape-sensitive egress time. The timing arc alone cannot identify the proposed giant."
images:
  figure: findings/followups/kepler-603-hidden-giant/assets/sap-timing/timing.png
  figure_caption: "Q2 SAP flux in parts per thousand and c timing residuals. Error bars show sensitivity to residual shifts or exit calibration only."
evidence:
  - label: Kepler DR25
    value: "KIC 6786037, KOI 564.02, Q1–17 long cadence, SAP_QUALITY = 0"
  - label: Eight shared epochs
    value: "97.3 min peak to peak relative to the parent line. Maximum absolute timing difference 8.4 min."
  - label: Early exit
    value: "BKJD 246.47086 inferred center, 7.2 min calibration RMS plus shape and baseline uncertainty"
reproduce:
  command: python3 findings/followups/kepler-603-hidden-giant/code/sap-timing/audit.py
  data_inputs: "NASA Kepler DR25 SAP via MAST public S3, parent transit_times.csv, Holczer et al. 2016 Table 3"
  files:
    - path: findings/followups/kepler-603-hidden-giant/code/sap-timing/audit.py
      label: Download and refit from repository root
    - path: findings/followups/kepler-603-hidden-giant/code/sap-timing/times.csv
      label: Full fits including failed Q2 diagnostic at epoch -1
    - path: findings/followups/kepler-603-hidden-giant/code/sap-timing/egress.csv
      label: Exit midpoints in hours after prediction by window and ramp width
---

## What replicated

I tested Vladimir Moor and Claude's timing result using the same Kepler exposures with a different flux product and fit. For c, the residual moves from +37 min through −43 min to +54 min. Across the eight shared times, changing the baseline from quadratic to linear shifts centers by at most 2.3 min. Widening both ramps from 2 to 3 h shifts them by up to 9.9 min.

I linearly interpolated the parent's 57 b residuals to the eight SAP times and removed a separate unweighted line versus c epoch from each series. Pearson r is 0.985 and stays at 0.973–0.991 when dropping each epoch and refitting the lines. This describes shared curvature over a short span. I did not refit b, determine a unique period or mass, or validate the 2027 forecast. A radial velocity test remains important.

## An earlier timing needs care

The Q2 event absent from the parent table is already in [Holczer et al. 2016, Table 3](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/225/9/table3&KOI=564.02) at N=0. Their expected time plus 67 days and 24 min gives BKJD 246.48355. The SAP baseline changes across ingress. A smooth full fit gives an anomalous 7990 ppm depth and 4.19 h residual-shift scatter. Reject that fit.

Using only 0–20 h after prediction (40 samples), a 2 h exit ramp with free depth and linear trend gives 3951 ppm and a halfway point at +6.982 h. Subtracting the median exit-to-center lag of 6.244 h from the eight shared events gives +44.3 min, 18.3 min earlier than Holczer. Leave-one-out calibration RMS is 7.2 min (maximum absolute error 13.0 min). Recalibrating for each combination of 16, 20 or 23 h endpoints and 1.5, 2 or 2.5 h ramps gives +44.3 to +55.5 min. This assumes similar durations and shares calibration data with the parent. Keep Q2 outside the main comparison pending a fit with an explicit baseline step.

## Reproduction

Tested with Python 3.11, NumPy 2.4.6, SciPy 1.17.1, Astropy 8.0.3 and Matplotlib 3.11.2. The script caches 17 public FITS files and prints SHA-256 hashes. BKJD is BJD TDB minus 2454833. Search epochs −2 through 9 around BKJD 374.350444 + 127.9103390 × epoch, taking the best-covered single quarter within ±24 h. Require 65 finite clean points and six within 2 h of each nominal edge at ±6 h. Epochs −2, 2 and 9 fail. The 65-point cut includes epoch 7 (70 points), missed at 75. Fits use a 14.6 h trapezoid, free depth and center, and soft L1 loss at 400 ppm. Cyclic residual shifts ignore gaps and give a sensitivity scale. No other planets were masked. Nearby events and correlated noise may bias individual times.
