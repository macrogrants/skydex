---
parent: 2025-nm236
id: season-holdouts-and-massless-saturn
title: 2025 NM236 survives four observing-season tests and a massless-Saturn control
kind: follow-up
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: All four refits recover a trailing phase followed by a leading phase. The sequence appears in 100/100 new covariance draws with Saturn and 0/100 without its gravity. The onset depends on the definition.
evidence:
- label: Orbit fit
  value: 35 MPC positions, 0.232 arcsec radial RMS
- label: Omitted seasons
  value: 0.247–0.386 arcsec RMS, maximum error 0.656 arcsec
- label: Nominal full-planet run
  value: Last leading-side turn at +5,708 years
reproduce:
  command: python3 findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/audit.py
  files:
  - path: findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/audit.py
    label: Orbit fit, leave-one-season-out tests and integrations
  - path: findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/inputs.json
    label: MPC measurements and state, JPL control orbit
  - path: findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/holdouts.csv
    label: Predictions for the omitted seasons
  - path: findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/tests.csv
    label: Classification for every trajectory, control and threshold
  - path: findings/followups/2025-nm236/code/season-holdouts-and-massless-saturn/tracks.csv
    label: Nominal angle and semimajor axis difference at ten-year intervals
  data_inputs: MPC get-obs and get-orb, MPC observatory constants, JPL SBDB orbit 10 for 2019 UO14 and DE440s. Run in the code directory with --fetch to refresh inputs in a separate copy.
plot:
  mode: timeseries
  x_label: Years from JD 2461200.5
  y_label: Mean longitude relative to Saturn (degrees)
  series:
  - label: Eight planets and Pluto, nominal orbit
    style: line
    color: '#0284c7'
    points:
    - [-180, 261.98]
    - [-150, 294.3]
    - [-120, 309.31]
    - [-90, 314.56]
    - [-60, 316.28]
    - [-30, 308.87]
    - [0, 301.68]
    - [30, 293.22]
    - [60, 283.11]
    - [90, 272.05]
    - [120, 258.14]
    - [150, 244.58]
    - [180, 233.0]
    - [210, 225.24]
    - [240, 219.62]
    - [270, 220.13]
    - [300, 222.81]
    - [330, 228.82]
    - [360, 237.19]
    - [390, 245.53]
    - [420, 252.13]
    - [450, 260.28]
    - [480, 266.1]
    - [510, 274.62]
    - [540, 288.53]
    - [570, 303.3]
    - [600, 311.2]
    - [630, 307.03]
    - [660, 295.74]
    - [690, 281.56]
    - [720, 267.05]
    - [750, 256.0]
    - [780, 249.22]
    - [810, 246.57]
    - [840, 249.29]
    - [870, 254.85]
    - [900, 264.2]
    - [930, 274.99]
    - [960, 283.36]
    - [990, 289.57]
    - [1020, 297.23]
    - [1050, 303.96]
    - [1080, 310.5]
    - [1110, 313.93]
    - [1140, 310.27]
    - [1170, 302.76]
    - [1200, 295.67]
    - [1230, 289.66]
    - [1260, 287.17]
    - [1290, 286.1]
    - [1320, 288.76]
    - [1350, 292.93]
    - [1380, 298.58]
    - [1410, 304.19]
    - [1440, 307.96]
    - [1470, 307.9]
    - [1500, 304.59]
    - [1530, 298.18]
    - [1560, 290.76]
    - [1590, 283.19]
    - [1620, 277.05]
    - [1650, 272.31]
    - [1680, 270.18]
    - [1710, 269.91]
    - [1740, 271.7]
    - [1770, 275.11]
    - [1800, 278.92]
    - [1830, 282.62]
    - [1860, 285.9]
    - [1890, 286.23]
    - [1920, 286.1]
    - [1950, 282.49]
    - [1980, 278.2]
    - [2010, 270.91]
    - [2040, 262.83]
    - [2070, 254.63]
    - [2100, 246.04]
    - [2130, 239.65]
    - [2160, 233.9]
    - [2190, 230.89]
    - [2220, 229.04]
    - [2250, 229.87]
    - [2280, 231.06]
    - [2310, 234.3]
    - [2340, 236.6]
    - [2370, 239.25]
    - [2400, 240.09]
    - [2430, 238.66]
    - [2460, 235.26]
    - [2490, 229.01]
    - [2520, 220.97]
    - [2550, 212.81]
    - [2580, 203.3]
    - [2610, 195.88]
    - [2640, 188.07]
    - [2670, 183.07]
    - [2700, 178.91]
    - [2730, 177.39]
    - [2760, 176.82]
    - [2790, 178.35]
    - [2820, 179.27]
    - [2850, 181.78]
    - [2880, 182.11]
    - [2910, 183.1]
    - [2940, 180.88]
    - [2970, 178.3]
    - [3000, 172.59]
    - [3030, 166.35]
    - [3060, 158.02]
    - [3090, 149.9]
    - [3120, 140.96]
    - [3150, 133.37]
    - [3180, 126.92]
    - [3210, 122.64]
    - [3240, 121.06]
    - [3270, 120.89]
    - [3300, 123.28]
    - [3330, 125.22]
    - [3360, 128.4]
    - [3390, 129.84]
    - [3420, 131.01]
    - [3450, 129.62]
    - [3480, 127.37]
    - [3510, 122.08]
    - [3540, 116.4]
    - [3570, 108.13]
    - [3600, 100.5]
    - [3630, 91.91]
    - [3660, 85.08]
    - [3690, 79.46]
    - [3720, 76.22]
    - [3750, 74.81]
    - [3780, 75.81]
    - [3810, 77.83]
    - [3840, 81.95]
    - [3870, 85.03]
    - [3900, 88.82]
    - [3930, 90.19]
    - [3960, 90.56]
    - [3990, 88.18]
    - [4020, 84.19]
    - [4050, 77.77]
    - [4080, 70.99]
    - [4110, 63.2]
    - [4140, 57.3]
    - [4170, 53.28]
    - [4200, 53.45]
    - [4230, 56.13]
    - [4260, 61.93]
    - [4290, 67.15]
    - [4320, 71.39]
    - [4350, 73.99]
    - [4380, 73.16]
    - [4410, 70.68]
    - [4440, 64.88]
    - [4470, 57.88]
    - [4500, 50.85]
    - [4530, 46.58]
    - [4560, 49.87]
    - [4590, 56.64]
    - [4620, 62.23]
    - [4650, 69.32]
    - [4680, 76.27]
    - [4710, 83.99]
    - [4740, 94.47]
    - [4770, 104.49]
    - [4800, 110.75]
    - [4830, 113.82]
    - [4860, 112.59]
    - [4890, 106.76]
    - [4920, 96.59]
    - [4950, 83.49]
    - [4980, 68.48]
    - [5010, 56.71]
    - [5040, 50.4]
    - [5070, 54.63]
    - [5100, 67.49]
    - [5130, 82.12]
    - [5160, 91.91]
    - [5190, 98.96]
    - [5220, 106.12]
    - [5250, 113.66]
    - [5280, 120.84]
    - [5310, 130.07]
    - [5340, 136.24]
    - [5370, 140.43]
    - [5400, 140.98]
    - [5430, 137.59]
    - [5460, 129.88]
    - [5490, 119.61]
    - [5520, 105.85]
    - [5550, 92.34]
    - [5580, 79.98]
    - [5610, 69.24]
    - [5640, 60.88]
    - [5670, 53.54]
    - [5700, 46.23]
    - [5730, 49.55]
    - [5760, 54.32]
    - [5790, 62.01]
    - [5820, 84.01]
    - [5850, 109.66]
    - [5880, 132.18]
---

## Findings

This is an AI-assisted self-audit of my original submission. A separate fit and a different way of counting turns support temporary motion in step with Saturn. I would qualify the timing of the first Trojan phase.

### How well does the orbit predict unseen measurements?

I refitted all 35 MPC positions from Pan-STARRS and Rubin, using a minimum uncertainty of 0.08 arcseconds per coordinate, light time and topocentric parallax. The fit gives barycentric a = 9.66295 au, e = 0.307457 and i = 16.75599° at JD 2461200.5. The standard deviation of a in 100 linear covariance draws is 0.000092 au. The radial RMS is 0.232 arcseconds. I then left out each observing season, refitted the other three and predicted the omitted positions.

| Season omitted | Positions | Radial RMS (arcsec) | Largest miss (arcsec) |
|---|---:|---:|---:|
| 2022 | 5 | 0.260 | 0.383 |
| 2023 | 6 | 0.386 | 0.656 |
| 2025 | 15 | 0.247 | 0.376 |
| 2026 | 9 | 0.282 | 0.585 |

### Does Saturn drive the motion?

I integrated from 1,800 years before the epoch to 7,000 years after it. I tested a broader question than the exact sequence of labels in the original report. Is there a complete swing on the trailing side early on and another on the leading side later, without passing Saturn's mean longitude in between?

- WHFast with a 0.125-year step and four giant planets gave 100/100 for 100 new random draws and 0/100 for the same draws with Saturn made massless. The nominal fit, the MPC state and each of the four reduced fits also passed with Saturn and failed without its gravity.
- I repeated the six central trajectories with adaptive IAS15 and with four-day WHFast including all eight planet systems and Pluto. The results agreed. The known Saturn Trojan [2019 UO14, Hui et al.](https://arxiv.org/abs/2409.19725) passed the current L4 test in all three models and failed it in the massless controls.
- The plot shows the nominal all-planet trajectory. The trailing oscillations give way to a slow passage through 180°, then leading oscillations. The last leading-side turn is at +5,708 years. At 40° prominence the giant-planet draws put that turn at +5,706 to +5,710 years (16th–84th percentiles). This spread describes only the sampled orbital uncertainties.

### What counts as a swing?

I unwrapped the difference in heliocentric mean longitude and averaged complete 31-point windows sampled every two years. I required three consecutive extrema, the raw angle inside 190–350° for L5 or 10–170° for L4, and a change in sign of the semimajor-axis difference with absolute mean below 0.5 au. The L5 cycle must lie between −500 and +2,000 years and the L4 cycle between +3,500 and +6,200 years. From 0 to +5,500 years the angle must stay between 10° and 350°. The time windows target the reported episode. This is a check of that prediction, not a blind search. Peak prominences of 20°, 30°, 40° and 50° all gave the same pass counts.

In the nominal run a trailing cycle can be counted from the maximum near −74 years or from the next minimum near +258 years. The parent classifier labels overlapping cycles in succession. The first date carrying an L5 label therefore depends on the convention. The counts above do not replace the stricter 91/101 and 93/101 sequence counts, establish an exact capture date or guarantee stability. The simulations assume gravity alone. Future cometary activity could change the trajectory.

### Reproduction

Run the command above in a checkout with Python 3.12 and the dependencies listed at the top of the script. It reads the adjacent input snapshot, downloads the JPL kernel and mass parameters, and writes CSV tables in the working directory. To refresh the MPC and JPL inputs, run a copy of the script with `--fetch` in a new directory. In tests.csv, index 0 is the full fit, 1 the MPC solution, 2–5 the season omissions in chronological order, 6 the control and 7–106 the draws.
