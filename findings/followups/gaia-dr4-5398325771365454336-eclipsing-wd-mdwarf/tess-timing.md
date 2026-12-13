---
parent: gaia-dr4-5398325771365454336-eclipsing-wd-mdwarf
id: tess-timing
title: "Four TESS sectors recover the 4.428-hour eclipse within half a minute of the Gaia prediction"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "TESS sectors 63, 90, 100 and 101 place the primary within 0.5 min of the Gaia prediction. The eclipse deficit peaks within 0.49 pixel of the target in every usable sector. Sector 111 has anomalously low contrast."
images:
  figure: findings/followups/gaia-dr4-5398325771365454336-eclipsing-wd-mdwarf/assets/tess-timing/539832.jpg
  figure_caption: "Weighted flux around the Gaia prediction (dotted), fitted center (orange) and deficit divided by its event standard error. Green marks the nearest target pixel. Sector 111 is shown for diagnosis only."
evidence:
  - label: "Usable primary windows"
    value: "502 over four sectors, 124 + 131 + 125 + 122"
  - label: "TESS linear fit in TCB"
    value: "MJD 60746.64993 + 0.184497546 × cycle, largest sector residual 0.30 min"
reproduce:
  command: "python findings/followups/gaia-dr4-5398325771365454336-eclipsing-wd-mdwarf/code/tess-timing/timing.py"
  files:
    - path: findings/followups/gaia-dr4-5398325771365454336-eclipsing-wd-mdwarf/code/tess-timing/timing.py
      label: "TESSCut retrieval, timing profiles, cycle bootstrap and deficit maps"
  data_inputs: "Parent Gaia ephemeris at a2ebda156c15f6dc60dbf0e30d247236ce57548a and MAST TESSCut 9 by 9 pixels. Python 3, NumPy, requests, SciPy, Astropy and Matplotlib."
---

## Prediction from the Gaia visits

I folded TESS at Ryan Haraki's period of 0.1844975 days and epoch MJD TCB 57144.520892 after converting the TESS barycentric TDB times to TCB. I allowed each sector's center to move up to 25 minutes and fit a ten-minute box smoothed over a 200-second exposure. Each usable sector places the dip close to the original prediction.

| Sector | Offset (minutes) | Fitted primary deficit | Half-cycle control | Peak offset (pixels) |
|---|---|---|---|---|
| 63 | -0.4 | 0.628 ± 0.022 | +0.009 ± 0.020 | 0.48 |
| 90 | -0.5 | 0.631 ± 0.022 | -0.027 ± 0.021 | 0.28 |
| 100 | +0.2 | 0.648 ± 0.020 | +0.017 ± 0.022 | 0.31 |
| 101 | -0.2 | 0.602 ± 0.022 | +0.023 ± 0.022 | 0.36 |

Deficits are weighted electrons/s with standard errors across windows. The raw and standardized peaks agree. These averages do not imply that every eclipse is individually significant. The control tests for a narrow dip against the local baseline. It does not measure the broad reflection wave.

An equal-weight fit to the four sector centers gives **MJD TCB 60746.64993 + 0.184497546 × cycle**. Resampling cycles within each sector 500 times gives conditional standard deviations of 0.000055 d in epoch and 0.000000021 d in period. The formal scatter excludes shape, clock and detrending systematics. This agrees with the Gaia clock and does not yet reach the requested period precision below 0.00000001 d.

## Data checks

I kept finite QUALITY-zero frames, subtracted the pixel medians and frame median residuals, removed the highest background decile, applied a 25-sample running median subtraction and clipped at six robust standard deviations. Gaussian weights have width 0.75 pixel. Each core spans ±5 minutes, with flanks 13 to 29 minutes on either side. I excluded sector 111 after inspection because its weighted scatter was just 0.027 electrons/s compared with 0.35 to 0.39 in the four usable sectors and its median scene was near zero.

The data support the photometric period and approximate position. The cadence cannot resolve contact times to seconds. Unresolved blends, component masses and spectroscopic classification remain open.

Run from a clean repository root. The script caches ZIPs and writes a figure and console measurements. Credit to Ryan Haraki for the original candidate and Gaia ephemeris, ESA Gaia/DPAC and NASA TESS, MIT and STScI MAST TESSCut. Follow-up by Logan Jacobs, Tampa Florida with OpenAI findings/followups/gaia-dr4-5398325771365454336-eclipsing-wd-mdwarf/code/tess-timingx and three GPT-6.3 Astra agents.
