---
parent: gaia-dr4-495742648772328576
id: tess-season-test
title: "WDJ043355+680719 predicts held-out nights near 615 seconds within all eight seasons"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "The seasonal fit beats a constant in all eight ZTF years but loses predictive power across years. TESS sector 59 supports the band with uncertain localization."
images:
  figure: findings/followups/gaia-dr4-495742648772328576/assets/tess-season-test/wd-maps.png
  figure_caption: "TESS median scene, standardized signal and comparison frequencies. Green crosses mark the input position. The red star marks the test statistic at zero frequency offset."
evidence:
  - label: "Pooled ZTF prediction score"
    value: "R² = -0.054 holding out whole years and -0.096 predicting 2023 to 2025 from earlier years"
reproduce:
  command: "python findings/followups/gaia-dr4-495742648772328576/code/tess-season-test/tess.py && python findings/followups/gaia-dr4-495742648772328576/code/tess-season-test/seasons.py"
  files:
    - path: findings/followups/gaia-dr4-495742648772328576/code/tess-season-test/tess.py
      label: "Extract TESSCut pixels, measure the signal and run 200 frequency controls"
    - path: findings/followups/gaia-dr4-495742648772328576/code/tess-season-test/seasons.py
      label: "Compare seasonal and cross-year predictions and simulate fixed clocks"
  data_inputs: "From repository root with parent data at cda8aff95b8364ef29be83aac77dc27c320422fc. Public MAST TESSCut and parent Gaia and ZTF photometry. Python 3 with requests, NumPy, SciPy, pandas, Astropy and Matplotlib."
---
## How far does the signal predict?

After subtracting per-filter medians across the 2,025 ZTF points, I split each year (2018 to 2025) into alternating observed nights. I fit a weighted sinusoid plus constant within 0.03 cycles/day of 140.50 on one half and predict the other, then swap halves. Relative to the training mean, the pooled reduction in weighted squared error within a year ranges from 4.9% to 31.0%. The central band beats both daily alternatives (±1.00274 cycles/day) in six years. The search band and filter normalization use prior information.

Holding out entire years reverses that gain. The fitted annual peaks span 0.01852 cycles/day. In 300 simulations I kept the dates, errors and each fitted seasonal amplitude, imposed a common 140.5051 cycles/day signal and randomly flipped the sign of local fit residuals by night. Only seven spans reached the observed width. That comparison depends on the assumed noise and amplitude model. Beating and changing phase remain possible. These measurements do not identify an individual pulsation mode.

## Independent photometry

Sector 59 gives the strongest TESS result at 140.505 cycles/day (amplitude 0.0214, zero controls as high). Its standardized peak is 0.29 pixel from the target, but the raw maximum is 5.37 pixels away. Sectors 73 and 86 give amplitudes 0.0182 and 0.0110 with 7 and 91 controls as high and standardized peaks 3.30 and 3.81 pixels away. One control equals or exceeds the combined statistic. The location is unreliable across sectors, so the strongest evidence remains the recurring seasonal ZTF signal.

## How to read the TESS test

For each 9 by 9 pixel cutout I subtract the median scene and residual frame background, reject flagged and high-background data, and detrend in three-hour blocks. A Gaussian weight centered on the input position (width 0.75 pixel) gives an instrumental signal in weighted electrons per second. Blending, exposure averaging and filtering can dilute it. I take the largest squared amplitude at five frequencies from 140.495 to 140.515 cycles/day in steps of 0.005, allowing free phase. The map combines standardized sine and cosine in quadrature.

I repeat the test at 200 frequency offsets from ±0.24 to ±6.18 cycles/day in steps of 0.06. For a combined comparison I divide each sector statistic by the median absolute control value for that sector and average at matching offsets. Counts give local context only. The controls share sampling and noise, so these ranks are not false-alarm probabilities.

Original report by Nikhil Vinay Sharma. Follow-up analysis by Logan Jacobs, Tampa Florida with OpenAI findings/followups/gaia-dr4-495742648772328576/code/tess-season-testx and three GPT-6.3 Astra agents. Data credits include NASA TESS, MIT, STScI/MAST TESSCut, ZTF, Caltech/IPAC IRSA, SNAD and ESA Gaia/DPAC.
