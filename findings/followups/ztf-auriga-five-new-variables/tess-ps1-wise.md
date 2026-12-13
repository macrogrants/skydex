---
parent: ztf-auriga-five-new-variables
id: tess-ps1-wise
title: "TESS recovers unequal eclipses in two Auriga binaries and Pan-STARRS extends three signals back to 2010"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "Both eclipse clocks predict unequal dips in TESS sectors 59 and 86. Earlier Pan-STARRS data support three ZTF templates and NEOWISE W1 shows recurrence. The fifth star still admits a half-period interpretation."
images:
  figure: findings/followups/ztf-auriga-five-new-variables/assets/tess-ps1-wise/eclipsers.jpg
  figure_caption: "A1 then A2, each in sectors 59 and 86. TESS flux folded at ZTF phase, median scene and two deficit maps divided by event standard errors. Green crosses mark predicted positions. Panels scale separately."
evidence:
  - label: "A1 primary minus secondary in sectors 59 and 86"
    value: "+0.180 ± 0.037 and +0.255 ± 0.056 weighted electrons/s"
  - label: "A2 primary minus secondary in sectors 59 and 86"
    value: "+0.301 ± 0.025 and +0.260 ± 0.039 weighted electrons/s"
reproduce:
  command: "python findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/tess.py && python findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/optical.py && python findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/wise.py"
  files:
    - path: findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/tess.py
      label: "TESSCut photometry, local controls and localization"
    - path: findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/optical.py
      label: "ZTF templates and PS1 predictions"
    - path: findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wise/wise.py
      label: "NEOWISE extraction and block controls"
  data_inputs: "Parent catalog.csv at 7437ca9e5f36410c316a4beccb2e06e3318ec04f, MAST TESSCut and PS1 DR2, IRSA ZTF and NEOWISE-R. Python 3, requests, NumPy, Matplotlib and Astropy."
---

## The two eclipse clocks

I kept the periods and epochs from Daniel Zagaynov's catalog fixed. The first two stars show two dips per cycle in each TESS sector. The deeper dip consistently falls at phase zero relative to its local findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wiseline. This supports the full ZTF periods over equal dips every half period.

| Parent star | Sector | Primary / secondary events | Primary deficit | Secondary deficit |
|---|---|---|---|---|
| A1 J052543.67+495505.2, 0.753053 d | 59 | 29 / 29 | 0.345 ± 0.021 | 0.161 ± 0.025 |
| A1 | 86 | 20 / 18 | 0.370 ± 0.030 | 0.135 ± 0.036 |
| A2 J052918.46+492440.2, 0.460353 d | 59 | 48 / 47 | 0.577 ± 0.017 | 0.272 ± 0.016 |
| A2 | 86 | 33 / 35 | 0.533 ± 0.024 | 0.266 ± 0.028 |

Units are weighted electrons/s with standard errors across events. The paired differences above use only orbits with both dips and both sets of flanks. Quarter-phase controls range from -0.121 to +0.015. All eight standardized peaks fall within 0.88 pixel of the predicted positions. The raw A1 sector 86 secondary peak lies 4.39 pixels away. That sector has a changing findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wiseline and the direct comparison without flanks is weak for A1. Close blends remain possible.

I used finite QUALITY-zero 9 by 9 cutouts, temporal median subtraction per pixel, spatial median subtraction per exposure, removal of the highest background decile, five robust sigma clipping and Gaussian weights of width 0.75 pixel. Each core is compared with equally weighted flanks. A1 and A2 core half-widths are 0.04 and 0.06 cycles. I treated HMJD as heliocentric UTC and added 69.184 seconds for comparison with BTJD, neglecting the few-second Sun to barycenter difference. Omitting that correction preserved both orderings.

## Earlier optical and infrared data

| Star | PS1 points / nights | PS1 correlation | Nearby frequencies tying or beating prediction / 5000 | W1 points | W1 correlation |
|---|---|---|---|---|---|
| A1 | 78 / 37 | 0.702 | 0 | 291 | 0.249 |
| A2 | 68 / 33 | 0.524 | 0 | 290 | 0.292 |
| A3 J052406.54+500444.5 | 71 / 34 | 0.754 | 33 | 212 | 0.194 |
| A4 J052455.99+502550.5 | 46 / 22 | 0.143 | 1246 | 280 | 0.126 |
| A5 J052317.18+491839.4 | 52 / 26 | 0.201 | 912 | 8 | insufficient |

Pan-STARRS spans MJD 55239 to 57056 across the sample, before the ZTF measurements. I fit ZTF r alone with ten harmonics for the eclipsers and four for the others, centering predictions and observations separately within each PS1 filter. The 1 arcsec cone requires S/N at least 20 and psfQfPerfect at least 0.85. Removing any single night leaves correlations of at least 0.628, 0.449 and 0.714 for A1 through A3. Controls vary frequency uniformly within ±5% with template and epoch fixed. These counts are exploratory. A3's 25.28916-day period uncertainty accumulates over this findings/followups/ztf-auriga-five-new-variables/code/tess-ps1-wiseline. TESS has too few complete cycles to test A3 here.

NEOWISE-R W1 uses a six-harmonic ZTF r model. With coherent phase shifts in ten-day blocks, 0, 0, 12 and 31 of 1,999 scrambles match or exceed the observed correlation for A1 through A4. W1 alone cannot select the full eclipse periods. W2 gives no strong corroboration. Both tests share ZTF training data.

A4 shows two waves in TESS but displaced raw peaks complicate attribution. A5's paired local differences are +0.012 ± 0.035 and -0.096 ± 0.056. The choice between 1.73517 and 0.86759 days stays open. No stellar masses or unique physical types follow from these checks.

Run from a clean repository root with network access. Scripts cache downloads and write tables and images. Credit to Daniel Zagaynov for the findings, NASA TESS and STScI MAST, Pan-STARRS1 and its contributing institutions, ZTF, NEOWISE and Caltech/IPAC IRSA. Follow-up by Logan Jacobs, Tampa Florida with OpenAI Codex and three GPT-6.3 Astra agents.
