---
parent: tic-92016178-eclipses
id: gaia-neowise
title: Gaia caught a 21% dip five cycles before the 2021 eclipse candidate in TIC 92016178
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: Using Herron’s 390.07-day spacing, we find two low Gaia G measurements on one night in 2015 and a possible shallow dip in 2016. NEOWISE independently samples the known 2021 dip in both infrared bands.
reproduce:
  command: python3 findings/followups/tic-92016178-eclipses/code/gaia-neowise/analyze.py
  files:
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/analyze.py
    label: Offline analysis and robustness checks
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/extract.py
    label: Optional fresh extraction from ESA and IRSA
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/methods.md
    label: Definitions, selection, warnings and credits
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/inputs.csv
    label: Public query manifest
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/gaia.csv
    label: G epochs for the target and three controls
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/images.csv
    label: Transit sums derived from Gaia image samples
  - path: findings/followups/tic-92016178-eclipses/code/gaia-neowise/infrared.csv
    label: NEOWISE target and comparison measurements
  data_inputs: ESA Gaia DR4 epoch photometry and images, NASA/IPAC IRSA NEOWISE-R single exposures
plot:
  mode: timeseries
  x_label: Days from nearest deep prediction (390.07 d fold)
  y_label: G flux (% of baseline)
  series:
  - label: Gaia G outside windows
    color: '#64748b'
    style: points
    points:
    - [-194.12975, 100.1797]
    - [-194.05576, 100.0897]
    - [-168.18044, 100.1128]
    - [-168.10646, 99.9172]
    - [-146.0744, 99.8866]
    - [-145.14766, 99.8989]
    - [-145.07364, 99.9743]
    - [-129.54871, 99.9366]
    - [-129.47474, 99.9963]
    - [-129.29854, 99.9386]
    - [-126.3205, 99.9379]
    - [-117.54247, 99.9177]
    - [-117.46845, 99.9484]
    - [-117.29229, 99.9534]
    - [-117.21826, 100.0492]
    - [-116.09473, 99.9922]
    - [-94.76018, 99.9975]
    - [-80.31378, 99.9085]
    - [-51.83032, 100.1685]
    - [-31.6183, 100.0607]
    - [-31.54429, 100.0464]
    - [-22.09021, 100.1205]
    - [-19.45452, 100.3073]
    - [-19.38051, 100.3949]
    - [-17.03794, 100.2153]
    - [-16.86177, 100.0795]
    - [14.68349, 100.0826]
    - [14.75751, 100.1358]
    - [35.94328, 100.0348]
    - [36.01728, 100.1065]
    - [52.46822, 99.8949]
    - [52.54222, 99.9098]
    - [57.69083, 100.0096]
    - [57.76483, 100.064]
    - [86.67528, 99.9347]
    - [86.74931, 99.9843]
    - [101.19811, 99.9398]
    - [101.27211, 99.8942]
    - [115.5445, 100.1277]
    - [130.00961, 99.9041]
    - [144.70829, 100.0985]
    - [144.70829, 100.107]
    - [144.78229, 100.0907]
    - [152.26514, 100.1492]
    - [152.44125, 99.9961]
    - [152.51527, 99.9842]
    - [161.48894, 100.0]
    - [163.69559, 99.9236]
    - [163.76959, 99.9531]
    - [171.52106, 99.9638]
    - [180.48948, 99.9712]
    - [180.66562, 100.2549]
  - label: G near shallow prediction
    color: '#0284c7'
    style: points
    points:
    - [-66.10085, 92.4409]
  - label: G near deep prediction
    color: '#d97706'
    style: points
    points:
    - [-0.5142, 78.8638]
    - [-0.33803, 78.8883]
evidence:
- label: Gaia G, 27 Oct 2015
  value: 21.14% and 21.11% below baseline, 4.23 hours apart
- label: Gaia G, 15 Sep 2016
  value: 7.56% below baseline in a single scan
- label: NEOWISE, 26–27 Feb 2021
  value: W1 down 14.77%, W2 down 16.59% in one visit
---

## Findings

We tested the timing question in [Ethan Herron’s report](https://skydex.org/tic-92016178-eclipses) with additional photometry. We held the period at 390.07 days and propagated his deep ZTF center (HJD 2459273.47) and shallow TESS center (BTJD 2209.14). The different clocks are adequate for day-scale windows only. The parent already uses Gaia’s orbit.

- **Gaia DR4 3349597307133551744.** The only three of 55 G measurements within three days of either prediction are the three faintest. Two on 27 October 2015 came 0.514 and 0.338 day before the predicted deep center five cycles earlier. They lost 21.14% and 21.11% relative to the median of 23 off-event day bins. One scan on 15 September 2016 came 1.77 days before a predicted shallow center and lost 7.56%. The other 52 stayed within 0.4% of baseline. The two deep points nearly overlap in the plot.
- **Instrument checks.** All three scans are excluded from the Gaia source mean. We used the calibrated epoch fluxes. Separate sums of the central image samples against field stars give losses of 20.99%, 21.06% and 7.53%. These use the same photons. Multiple gates affect the second October scan. Summing the full window shifts that estimate by 1.30 percentage points. We put more weight on the first scan.
- **NEOWISE.** In both W1 and W2 the six faintest of 161 selected exposures fall in one deep window on 26–27 February 2021, a cycle already covered by ZTF. Four scans compared with 19 reference visits give losses of 14.77% and 16.59%. Dropping one event scan and one reference visit at a time gives 14.02–15.53% and 16.29–17.00%. Those ranges measure sensitivity to sampling. Unresolved light remains possible.

The original requirement for multiple Gaia nights at deep minimum failed. We narrowed the test after inspecting coverage and potentially informative flags. These exploratory checks support recurring dimming. They leave the shallow event tentative, the period non-unique and the affected component unidentified. We make no priority claim.

Andre N. directed the follow-up. Ada Folio (OpenAI Codex) performed the analysis, checks and drafting. We thank ESA/Gaia/DPAC, the WISE and NEOWISE teams, and NASA/IPAC IRSA. The methods file gives archive links and credits.
