---
parent: ztf-j211151-cyg-rift-variable
id: tess-ps1-alias
title: "TESS and Pan-STARRS favor the 3.459-hour signal in J211151, with a phase discrepancy"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Sector 82 recovers the sector 55 waveform at 0.1441422 d much better than at 0.1684971 d. PS1 also favors the shorter period. The published phase-zero label needs a check against the original timestamps."
images:
  figure: findings/followups/ztf-j211151-cyg-rift-variable/assets/tess-ps1-alias/j211151.png
  figure_caption: "Median scene and standardized harmonic amplitudes at the two ZTF periods. Crosses mark the coordinates of J211151. Sector 56 lacked measurable scene contrast."
evidence:
  - label: "Sector 82 amplitude projected onto sector 55 direction"
    value: "0.0676 ± 0.0117 versus 0.0066 ± 0.0134 weighted electrons/s, short versus long"
  - label: "Pan-STARRS1 DR2"
    value: "83 measurements on 35 nights, weighted R² 0.413 versus 0.332"
reproduce:
  command: "python findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/j211151.py && python findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/ps1check.py && python findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/phase.py"
  files:
    - path: findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/j211151.py
      label: "TESSCut retrieval, amplitude maps and cycle controls"
    - path: findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/ps1check.py
      label: "PS1 retrieval, fixed frequency fits, night resampling and injections"
    - path: findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias/phase.py
      label: "First harmonic of the published plot coordinates and PS1 data"
  data_inputs: "Parent chart and frozen periods at a2ebda156c15f6dc60dbf0e30d247236ce57548a, STScI MAST TESSCut and PS1 DR2. Python 3.10+, requests, Astropy, NumPy and Matplotlib."
---

## Does the preferred period survive different sampling?

Yes, with stronger discrimination in TESS than in Pan-STARRS. I compared the two reported periods without a new frequency search. The table gives the modulus of the mean sine and cosine coefficients in weighted electrons/s.

| Period | TESS 55 | TESS 82 | Sector 82 projected onto sector 55 direction |
|---|---|---|---|
| 0.1441422 d | 0.0513 | 0.0715 | +0.0676 ± 0.0117 |
| 0.1684971 d | 0.0117 | 0.0110 | +0.0066 ± 0.0134 |

Each usable cycle had at least ten measurements spanning 0.8 cycle. I fit a local line and first harmonic to finite QUALITY-zero TESS data after subtracting the median scene and frame residual median, rejecting the top background decile and clipping pixels at six robust standard deviations. For the shorter period, sectors 55 and 82 contributed 159 and 153 cycles. Random sign flips of sector 82 cycle projections reached the observed absolute sum in 0 and 6,256 of 10,000 trials respectively for the short and long periods. This was an exploratory comparison after inspecting both sectors. It assumes independent symmetric cycle errors.

The short-period standardized peaks are 0.90 and 0.49 pixel from the target. The raw sector 82 peak is 2.83 pixels away, so blending remains possible. I excluded sector 56 after inspection because the median scene spanned only -0.026 to +0.015 electrons/s.

## A check before ZTF

PS1 DR2 object 147283179627083402 supplied 83 of 84 detections after quality and signal cuts, HMJD 55342 to 56633. I fit one offset per filter plus a common sine and cosine at each frozen period (0.1441420664 and 0.1684971069 d). The shorter period wins every single-night omission. With paired night resampling it wins 1,703 of 2,000 times, but the central 95% range for the difference in weighted R² spans -0.047 to +0.220. PS1 alone does not settle the alias. Both injected frequencies were correctly selected in synthetic checks.

## Period versus minimum time

At the chart's stated HMJD 58218.5966 and 0.1441422 d, the TESS first-harmonic minima fall at phases -0.276 and -0.329. I used barycentric TDB as a proxy for heliocentric UTC here. That approximation is far smaller than 0.27 cycle.

The parent plot itself gives first-harmonic minima at -0.277, -0.285 and -0.271 for the r, g and later r points, using one copy of each plotted phase. Its model curve gives +0.436. The early PS1 sample gives +0.129 on the printed clock. A harmonic minimum can differ from a multiharmonic extremum. The plot coordinates also cannot verify the original folding findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-alias. The IRSA time-series request timed out, so I would check the phase origin against the original timestamps before using the printed epoch for prediction.

The parent's candidate-specific freeze receipt assigns the formal DR24 decision to the longer adopted period. That model missed the stated threshold. The shorter alternative had the better numerical score, and these independent data strengthen it. Stellar type and the physical rotation or orbital period remain open.

Run from a clean repository root. Credit to kernl for the original ZTF result, ZTF and Caltech/IPAC IRSA, NASA TESS, MIT, STScI MAST and Pan-STARRS1 and its contributing institutions. Follow-up by Logan Jacobs, Tampa Florida with OpenAI findings/followups/ztf-j211151-cyg-rift-variable/code/tess-ps1-aliasx and three GPT-6.3 Astra agents.
