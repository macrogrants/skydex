---
parent: 2012-yy6-mars-quasi-satellite
id: turning-point-boundary-check
title: Zero padding creates false turning points in the 2012 YY6 test
kind: correction
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: Using complete smoothing windows on the same trajectories reduces the two-sided turn count from 200/200 to 91/200. The nominal trajectory fails that test. All 200 still cross the −60° boundary around 2190.
reproduce:
  command: python3 findings/followups/2012-yy6-mars-quasi-satellite/code/turning-point-boundary-check/audit.py
  files:
  - path: findings/followups/2012-yy6-mars-quasi-satellite/code/turning-point-boundary-check/2012_YY6.json
    label: SBDB snapshot for 2012 YY6
  - path: findings/followups/2012-yy6-mars-quasi-satellite/code/turning-point-boundary-check/audit.py
    label: Reproduction script
  - path: findings/followups/2012-yy6-mars-quasi-satellite/code/turning-point-boundary-check/horizons_YY6.csv
    label: Relative mean longitude from Horizons
  - path: findings/followups/2012-yy6-mars-quasi-satellite/code/turning-point-boundary-check/yy6_replay.csv
    label: Turning-point counts for the nominal orbit and 200 draws
  data_inputs: JPL SBDB orbit 18, DE440s, the parent MERCURIUS integration and JPL Horizons elements
plot:
  mode: timeseries
  x_label: Year
  y_label: Relative mean longitude (deg)
  series:
  - label: Raw angle
    style: line
    color: '#0284c7'
    points:
    - [2175.457, -46.43076]
    - [2175.957, -46.8721]
    - [2176.457, -47.33144]
    - [2176.957, -47.7581]
    - [2177.457, -48.18113]
    - [2177.957, -48.60092]
    - [2178.457, -49.03048]
    - [2178.957, -49.4737]
    - [2179.457, -49.89926]
    - [2179.957, -50.32254]
    - [2180.457, -50.7269]
    - [2180.957, -51.16442]
    - [2181.457, -51.6142]
    - [2181.957, -52.11732]
    - [2182.457, -52.55099]
    - [2182.957, -52.9645]
    - [2183.457, -53.37088]
    - [2183.957, -53.78688]
    - [2184.457, -54.23943]
    - [2184.957, -54.68761]
    - [2185.457, -55.13944]
    - [2185.957, -55.56111]
    - [2186.457, -56.0076]
    - [2186.957, -56.45762]
    - [2187.457, -56.92725]
    - [2187.957, -57.38799]
    - [2188.457, -57.82702]
    - [2188.957, -58.27904]
    - [2189.457, -58.73635]
    - [2189.957, -59.2176]
    - [2190.457, -59.66309]
  - label: Zero-padded mean
    style: line
    color: '#ea580c'
    points:
    - [2175.457, -46.20203]
    - [2175.957, -46.64209]
    - [2176.457, -47.07777]
    - [2176.957, -47.51306]
    - [2177.457, -47.95094]
    - [2177.957, -48.38893]
    - [2178.457, -48.82444]
    - [2178.957, -49.25725]
    - [2179.457, -49.68896]
    - [2179.957, -50.1216]
    - [2180.457, -50.55618]
    - [2180.957, -50.99161]
    - [2181.457, -51.42606]
    - [2181.957, -51.85987]
    - [2182.457, -52.29485]
    - [2182.957, -52.73215]
    - [2183.457, -53.17151]
    - [2183.957, -53.61133]
    - [2184.457, -54.0516]
    - [2184.957, -54.49345]
    - [2185.457, -54.93821]
    - [2185.957, -55.38502]
    - [2186.457, -52.82679]
    - [2186.957, -50.24609]
    - [2187.457, -47.64022]
    - [2187.957, -45.01267]
    - [2188.457, -42.36445]
    - [2188.957, -39.6959]
    - [2189.457, -37.00656]
    - [2189.957, -34.29458]
    - [2190.457, -31.5602]
---

## Findings

**The published test does not establish turns on both sides of zero in all 200 clones.** The evidence supports a long interval near Mars in mean longitude. A quasi-satellite classification remains uncertain.

I reran the original 200 draws plus the nominal orbit with seed 7, 1-day steps and half-year samples over ±1,000 years. In each trajectory the parent script clips the angle to the continuous interval inside ±60° containing the epoch. It then applies a 20-sample boxcar with `np.convolve(..., mode="same")`. Zeros outside the clipped interval pull the average toward 0° at both ends. A steadily decreasing angle can therefore appear to reverse.

| Test on identical trajectories | Nominal | Random draws passing |
|---|---|---|
| Original zero padding | Pass | 200/200 |
| Complete windows only, same extrema test | Fail | 91/200 |
| Complete windows and ≥2° prominence | Fail | 88/200 |

At the nominal exit the raw angle goes from −55.56° to −59.66° between 2185.96 and 2190.46. The padded mean rises from −55.39° to −31.56°. With `mode="valid"` the nominal positive turn near +57.7° in 1942 persists and there is no negative turn. As a separate check, 651 pairs of heliocentric JPL Horizons elements sampled every 365 days from 1600 to 2250 also show no complete-window negative turn in the observed part of the interval.

All 200 draws retain the late boundary crossing. The count of 91 measures sensitivity to this criterion. It cannot estimate the probability of resonance. Early histories can be chaotic and some are clipped by the integration start. I would drop the “fourth” claim pending a dynamical classification. The original 1476 entry year is the clone median in this replay, while the nominal starts near 1418. The quoted perihelion of 0.486 au also exceeds Mercury’s aphelion of about 0.467 au.

The plot zooms in on the last 15 years inside the cut. The replay uses the parent scripts as distributed at commit `ce52e3f1525095ba0095c801bfd9fc0a5342543d`.

## Reproduction

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, jplephem 2.24, REBOUND 5.2.4. Run the command above from the repository root. The script writes a new results directory. This is an AI-assisted reanalysis by the original submitter (@ncvedi).
