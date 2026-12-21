---
parent: rubin-fink-146-tno-recoveries
id: 2025-nr549-subaru-magellan
title: Six 2023 positions for 2025 NR549 in Subaru and Magellan data
kind: follow-up
author: James Mifflin (@JM12344321)
date: '2026-12-21'
summary: Four Magellan positions and two Subaru positions may extend this object back to August 2023. The two observatories predict
  one another’s measurements to 0.23″ RMS or better.
evidence:
- label: Data added
  value: Two Subaru and four Magellan-Baade observations
- label: Joint fit
  value: 17 observations across 771 days, 0.156″ radial RMS
- label: Perihelion
  value: 36.44 au in this fit, 36.40 au in the parent study
plot:
  mode: timeseries
  x_label: Observation time (MJD UTC)
  y_label: Prediction error (arcsec)
  series:
  - label: Subaru excluded
    color: '#086F78'
    style: points
    points:
    - - 60169.28909
      - 0.1550078
    - - 60169.42757
      - 0.069427
  - label: Magellan excluded
    color: '#C05316'
    style: points
    points:
    - - 60200.99063
      - 0.0912017
    - - 60202.00166
      - 0.3046957
    - - 60223.00199
      - 0.2291794
    - - 60223.99968
      - 0.2360605
reproduce:
  command: python3 findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/replay.py de440s.bsp findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan
  files:
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/catalog.csv
    label: Object list, source counts, date spans and fitted orbital elements
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/positions.csv
    label: Measured positions, UTC times, observatory codes and source identifiers
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/tests.csv
    label: How well each orbit predicts observations held out of the fit
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/residuals.csv
    label: East, north and radial residuals by observation and test
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/design.json
    label: Initial states, observatory constants and test definitions
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/replay.py
    label: Refit the orbits and check the saved residuals
  - path: findings/followups/rubin-fink-146-tno-recoveries/code/2025-nr549-subaru-magellan/notes.txt
    label: Provenance, method, column definitions and limitations
  data_inputs: Run from the root of a SkyDex checkout with JPL de440s.bsp, Python 3.11+, NumPy, SciPy, astropy, astropy-iers-data,
    pyerfa, jplephem and a C compiler. Uses gravity.c from mifflin-decam-subaru-links.
---

## An earlier view of 2025 NR549

David Jiménez Alba extended the 2025 Rubin observations forward to 2026. I propose extending the record **back to 13 August 2023**. Six measurements carrying the same label, **t75502b**, appear in the MPC Isolated Tracklet File. The original reporters had already grouped them. The additional proposal here is their association with 2025 NR549.

| Omitted observations | Dates in 2023 UTC | Positions | Prediction RMS |
|---|---|---:|---:|
| Subaru (T09) | 13 August | 2 | 0.120″ |
| Magellan-Baade (269) | 13 and 15 September, 6 October | 4 | 0.229″ |

## Testing the link in both directions

Each test combines 11 published 2025 positions with the 2023 data from one telescope and predicts what the other saw. The largest withheld offset is 0.305″. Fitting all 17 measurements gives a radial RMS of 0.156″ and a perihelion distance of 36.44 au.

The [parent catalog](https://github.com/Belzedar94/rubin-fink-146-tno-recoveries/blob/main/data/rubin_146_tno_recoveries.csv) gives 36.40 au. Its published state, propagated unchanged in my model, misses the six 2023 positions by 3.33″ RMS. The two solutions share the 2025 measurements. This comparison uses the parent state separately and leaves the six 2026 detections out of my fit. A combined fit with their individual positions would test the full span.

## Attribution and status

Credit for the observations belongs to the original Subaru, Magellan and Rubin teams, and for the 2026 recovery to Jiménez Alba. I tested the association with AI assistance including OpenAI Codex. I reported this link to the MPC on 10 December 2026. Its acceptance remains unverified. The six positions still had isolated status on 21 December UTC.
