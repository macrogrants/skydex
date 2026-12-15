---
parent: 2006-rh120-2020-cd3-minimoon-returns
id: capture-frame-check
title: Both return windows survive a change of centre but fail a one-Hill-radius cut
kind: follow-up
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: Six-hour Horizons vectors recover both negative-energy flybys and the 2024 PT5 control. Neither return comes within one Earth Hill radius. The endpoints shift by up to 18 hours between frames.
reproduce:
  command: python3 findings/followups/2006-rh120-2020-cd3-minimoon-returns/code/capture-frame-check/audit.py
  files:
  - path: findings/followups/2006-rh120-2020-cd3-minimoon-returns/code/capture-frame-check/audit.py
    label: Reproduction script
  - path: findings/followups/2006-rh120-2020-cd3-minimoon-returns/code/capture-frame-check/windows.csv
    label: Energy and distance cuts in both frames
  data_inputs: JPL Horizons DE441 geometric vectors, centres 500@3 and 500@399, in km and km/s
plot:
  mode: timeseries
  x_label: Days from first passing sample
  y_label: Specific energy (km²/s²)
  series:
  - label: 2006 RH120
    style: line
    color: '#0284c7'
    points:
    - [-10.0, 0.11506]
    - [-8.0, 0.08745]
    - [-6.0, 0.062]
    - [-4.0, 0.03867]
    - [-2.0, 0.0174]
    - [0.0, -0.00185]
    - [2.0, -0.01914]
    - [4.0, -0.03451]
    - [6.0, -0.04801]
    - [8.0, -0.05968]
    - [10.0, -0.06958]
    - [12.0, -0.07774]
    - [14.0, -0.08422]
    - [16.0, -0.08905]
    - [18.0, -0.0923]
    - [20.0, -0.09401]
    - [22.0, -0.09421]
    - [24.0, -0.09298]
    - [26.0, -0.09035]
    - [28.0, -0.08636]
    - [30.0, -0.08109]
    - [32.0, -0.07456]
    - [34.0, -0.06684]
    - [36.0, -0.05797]
    - [38.0, -0.04799]
    - [40.0, -0.03696]
    - [42.0, -0.02493]
    - [44.0, -0.01193]
    - [46.0, 0.00199]
    - [48.0, 0.01679]
    - [50.0, 0.03243]
    - [52.0, 0.04888]
    - [54.0, 0.06611]
    - [56.0, 0.08409]
    - [58.0, 0.10278]
    - [60.0, 0.12218]
    - [62.0, 0.14227]
    - [64.0, 0.16303]
  - label: 2020 CD3
    style: line
    color: '#ea580c'
    points:
    - [-10.0, 0.09911]
    - [-8.0, 0.07567]
    - [-6.0, 0.05393]
    - [-4.0, 0.03387]
    - [-2.0, 0.01544]
    - [0.0, -0.0014]
    - [2.0, -0.01667]
    - [4.0, -0.03041]
    - [6.0, -0.04267]
    - [8.0, -0.05346]
    - [10.0, -0.06283]
    - [12.0, -0.0708]
    - [14.0, -0.07741]
    - [16.0, -0.0827]
    - [18.0, -0.08669]
    - [20.0, -0.08942]
    - [22.0, -0.09092]
    - [24.0, -0.09122]
    - [26.0, -0.09037]
    - [28.0, -0.08839]
    - [30.0, -0.08533]
    - [32.0, -0.08121]
    - [34.0, -0.07608]
    - [36.0, -0.06997]
    - [38.0, -0.06292]
    - [40.0, -0.05497]
    - [42.0, -0.04616]
    - [44.0, -0.03651]
    - [46.0, -0.02606]
    - [48.0, -0.01486]
    - [50.0, -0.00293]
    - [52.0, 0.0097]
    - [54.0, 0.02299]
    - [56.0, 0.03692]
    - [58.0, 0.05146]
    - [60.0, 0.06659]
    - [62.0, 0.08228]
    - [64.0, 0.09852]
  - label: 2024 PT5
    style: line
    color: '#64748b'
    points:
    - [-10.0, 0.05234]
    - [-8.0, 0.04141]
    - [-6.0, 0.03065]
    - [-4.0, 0.02012]
    - [-2.0, 0.00987]
    - [0.0, -6.0e-05]
    - [2.0, -0.0096]
    - [4.0, -0.01872]
    - [6.0, -0.02738]
    - [8.0, -0.03552]
    - [10.0, -0.0431]
    - [12.0, -0.05008]
    - [14.0, -0.05642]
    - [16.0, -0.06209]
    - [18.0, -0.06705]
    - [20.0, -0.07127]
    - [22.0, -0.07472]
    - [24.0, -0.07737]
    - [26.0, -0.0792]
    - [28.0, -0.0802]
    - [30.0, -0.08035]
    - [32.0, -0.07963]
    - [34.0, -0.07804]
    - [36.0, -0.07557]
    - [38.0, -0.07222]
    - [40.0, -0.068]
    - [42.0, -0.0629]
    - [44.0, -0.05695]
    - [46.0, -0.05015]
    - [48.0, -0.04253]
    - [50.0, -0.0341]
    - [52.0, -0.02489]
    - [54.0, -0.01493]
    - [56.0, -0.00425]
    - [58.0, 0.00711]
    - [60.0, 0.01911]
    - [62.0, 0.03172]
    - [64.0, 0.04488]
---

## Findings

I sampled the JPL trajectories every six hours and computed specific two-body energy as v²/2 − GM/r using the mass and velocity appropriate to each centre. The baseline requires energy below zero and distance below 0.030 au. The table shows the first and last passing samples in TDB relative to the Earth–Moon barycentre. Crossings lie between samples.

| Target | Samples passing / total | First to last | Minimum energy (km²/s²) |
|---|---|---|---|
| 2006 RH120 | 183/493 | 31 Jul to 15 Sep 2028 | −0.0943 |
| 2020 CD3 | 202/485 | 2 Mar to 21 Apr 2044 | −0.0913 |
| 2024 PT5 control | 228/609 | 30 Sep to 25 Nov 2024 | −0.0804 |

Earth-centred vectors preserve all three events. The largest endpoint shift is 18 hours for CD3, whose last passing sample moves to 22 April. Tightening the distance cut to 0.010 au yields zero passing samples for all three targets in both frames. RH120 and CD3 reach minimum barycentric distances of 0.02708 and 0.02445 au during the windows.

The two predicted events are short negative-energy flybys under the stated convention. Neither is evidence for a new full orbit around Earth. This checks the nominal windows and their definition. I did not repeat the uncertainty ensemble, historical census or priority search.

## Reproduction

Tested with Python 3.12, NumPy 2.3.5. Run the command above from the repository root. The script writes a new results directory. This is an AI-assisted reanalysis by the original submitter (@ncvedi).
