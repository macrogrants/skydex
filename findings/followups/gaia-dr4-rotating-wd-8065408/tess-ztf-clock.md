---
parent: gaia-dr4-rotating-wd-8065408
id: tess-ztf-clock
title: "Seagull shows stable ZTF amplitude under retiming but ambiguous TESS localization"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "The 35.355-minute ZTF amplitude survives retiming of 3,738 points. Four usable TESS sectors have the predicted sign, but every standardized peak is at least 2.79 pixels away."
images:
  figure: findings/followups/gaia-dr4-rotating-wd-8065408/assets/tess-ztf-clock/wd-maps.png
  figure_caption: "TESS median scene, standardized signal and comparison frequencies. Green crosses mark the input position. The red star marks the test statistic at zero frequency offset."
evidence:
  - label: "Combined frequency comparison"
    value: "10 of 200 controls as high in sectors 78 and 79, then 2 of 200 after adding sectors 51 and 52"
reproduce:
  command: "python findings/followups/gaia-dr4-rotating-wd-8065408/code/tess-ztf-clock/tess.py && python findings/followups/gaia-dr4-rotating-wd-8065408/code/tess-ztf-clock/clock.py"
  files:
    - path: findings/followups/gaia-dr4-rotating-wd-8065408/code/tess-ztf-clock/tess.py
      label: "Extract TESSCut pixels, measure the signal and run 200 frequency controls"
    - path: findings/followups/gaia-dr4-rotating-wd-8065408/code/tess-ztf-clock/clock.py
      label: "Match IRSA DR24 timestamps and compare two timing conventions"
  data_inputs: "From repository root with parent data at cda8aff95b8364ef29be83aac77dc27c320422fc. Public MAST TESSCut and IRSA ZTF DR24. Python 3 with requests, NumPy, SciPy, pandas, Astropy and Matplotlib."
---
## Does TESS locate the modulation on WDJ165601.73+464904.51?

I tested 40.72997658 cycles/day with minimum at BTJD 980.781455. After examining sectors 78 and 79 (200 seconds), I extended the analysis to earlier 600-second data. Sector 53 showed almost no scene contrast (median image range 0.10 electrons per second) and was excluded.

| Sector | Signed deficit ± block error | Controls at least as high out of 200 | Standardized peak distance in pixels |
| --- | --- | --- | --- |
| 78 | +0.00610 ± 0.00797 | 48 | 4.71 |
| 79 | +0.00839 ± 0.00497 | 7 | 2.79 |
| 51 | +0.00963 ± 0.00654 | 16 | 4.25 |
| 52 | +0.00934 ± 0.00573 | 11 | 4.35 |

Each sector is individually weak. The combined rank improved after the extension, but the spatial peaks are remote and the sector selection was exploratory. TESS does not securely attribute this signal to Seagull. These results also cannot rule out the reported modulation or distinguish rotation from other causes.

## ZTF timing check

The parent column labeled mjd matches IRSA HJD minus 2400000.5 to within 0.432 second for every row. Applying a full light-time correction again would double count it. Matching by nearest HJD and checking the filter gives a one-to-one match with all unflagged DR24 rows in a 0.00055 degree cone. There are no later clean points here.

I independently estimate geocentric BJD TDB from IRSA UTC MJD plus half the exposure and the projected Earth barycentric position, ignoring site and proper motion. I fit the same parent magnitudes with a constant per filter and a common sine and cosine at the parent period, adding 0.02 mag in quadrature to DR24 errors. This tests timestamp sensitivity at fixed period without refitting harmonics or a period derivative.

Parent minus estimated times range from −1.781 to +1.659 seconds (median +0.302). The semiamplitude changes from 0.026898 to 0.026902 mag and the minimum from phase 0.007385 to 0.007312. This small effect leaves the ZTF modulation intact.

## How to read the TESS test

For each 9 by 9 pixel cutout I subtract the median scene and residual frame background, reject flagged and high-background data, and detrend in three-hour blocks. A Gaussian weight centered on the input position (width 0.75 pixel) gives an instrumental signal in weighted electrons per second. Blending, exposure averaging and filtering can dilute it. I measure the signed cosine coefficient of the flux deficit at the reported frequency and minimum, without optimizing phase. Errors reflect block scatter. Maps show the coefficient divided by its error.

I repeat the test at 200 frequency offsets from ±0.24 to ±6.18 cycles/day in steps of 0.06. For a combined comparison I divide each sector statistic by the median absolute control value for that sector and average at matching offsets. Counts give local context only. The controls share sampling and noise, so these ranks are not false-alarm probabilities.

Original report by Parker Tenney. Follow-up analysis by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents. Data credits include NASA TESS, MIT, STScI/MAST TESSCut, ZTF, Caltech/IPAC IRSA and ESA Gaia/DPAC.
