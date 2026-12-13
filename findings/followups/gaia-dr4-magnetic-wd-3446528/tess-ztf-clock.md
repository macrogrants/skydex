---
parent: gaia-dr4-magnetic-wd-3446528
id: tess-ztf-clock
title: "CSO 1300 has a positive TESS signal at the predicted 17.57-minute phase"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Sector 76 shows a modest deficit near the target at the predicted phase. A timing reconstruction shifts the fitted ZTF minimum by 0.0024 cycle across 1,644 matched measurements."
images:
  figure: findings/followups/gaia-dr4-magnetic-wd-3446528/assets/tess-ztf-clock/wd-maps.png
  figure_caption: "TESS median scene, standardized signal and comparison frequencies. Green crosses mark the input position. The red star marks the test statistic at zero frequency offset."
evidence:
  - label: "Sector 76 projected deficit"
    value: "+0.0174 ± 0.0058 weighted electrons per second, 0 of 200 controls as high"
reproduce:
  command: "python findings/followups/gaia-dr4-magnetic-wd-3446528/code/tess-ztf-clock/tess.py && python findings/followups/gaia-dr4-magnetic-wd-3446528/code/tess-ztf-clock/clock.py"
  files:
    - path: findings/followups/gaia-dr4-magnetic-wd-3446528/code/tess-ztf-clock/tess.py
      label: "Extract TESSCut pixels, measure the signal and run 200 frequency controls"
    - path: findings/followups/gaia-dr4-magnetic-wd-3446528/code/tess-ztf-clock/clock.py
      label: "Match IRSA DR24 timestamps and compare two timing conventions"
  data_inputs: "From repository root with parent data at cda8aff95b8364ef29be83aac77dc27c320422fc. Public MAST TESSCut and IRSA ZTF DR24. Python 3 with requests, NumPy, SciPy, pandas, Astropy and Matplotlib."
---
## A test at fixed phase

At 81.95754213 cycles/day with minimum at BTJD 919.790930, the 200-second sector 76 data give positive coefficients in both halves (+0.0157 and +0.0191). The raw and standardized map maxima are 0.82 pixel from CSO 1300. The standardized maximum is only 2.45, so the location is tentative.

I then added sector 49. Its +0.0084 ± 0.0056 has 24 controls as high and peaks 3.26 pixels away. The test frequency lies above the nominal Nyquist frequency for 600-second sampling. This sector can test a specified waveform but cannot independently distinguish it from aliases here. No control reaches the two-sector average. The evidence offers modest support for the modulation. It cannot establish magnetic rotation or a merger origin.

## ZTF timing check

The parent column labeled mjd matches IRSA HJD minus 2400000.5 to within 0.432 second for every row. Applying a full light-time correction again would double count it. Matching by nearest HJD and checking the filter gives a one-to-one match with all unflagged DR24 rows in a 0.00055 degree cone. There are no later clean points here.

I independently estimate geocentric BJD TDB from IRSA UTC MJD plus half the exposure and the projected Earth barycentric position, ignoring site and proper motion. I fit the same parent magnitudes with a constant per filter and a common sine and cosine at the parent period, adding 0.02 mag in quadrature to DR24 errors. This tests timestamp sensitivity at fixed period without refitting harmonics or a period derivative.

Parent minus estimated times range from −3.980 to +0.263 seconds (median −2.494). The fitted semiamplitude changes from 0.024679 to 0.024686 mag and the minimum from phase 0.000705 to 0.003124. The amplitude is robust to this choice, while precise timing comparisons should state the convention.

## How to read the TESS test

For each 9 by 9 pixel cutout I subtract the median scene and residual frame background, reject flagged and high-background data, and detrend in three-hour blocks. A Gaussian weight centered on the input position (width 0.75 pixel) gives an instrumental signal in weighted electrons per second. Blending, exposure averaging and filtering can dilute it. I measure the signed cosine coefficient of the flux deficit at the reported frequency and minimum, without optimizing phase. Errors reflect block scatter. Maps show the coefficient divided by its error.

I repeat the test at 200 frequency offsets from ±0.24 to ±6.18 cycles/day in steps of 0.06. For a combined comparison I divide each sector statistic by the median absolute control value for that sector and average at matching offsets. Counts give local context only. The controls share sampling and noise, so these ranks are not false-alarm probabilities.

Original report by Parker Tenney. Follow-up analysis by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents. Data credits include NASA TESS, MIT, STScI/MAST TESSCut, ZTF, Caltech/IPAC IRSA and ESA Gaia/DPAC.
