---
parent: 2025-nz546
id: rubin-only-orbit-check
title: Rubin-only refit supports the L5 candidate, with the archival link still open
kind: follow-up
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: Fitting 14 MPC positions and a Fink alert gives a = 30.194 au. The nominal orbit and 92/100 covariance draws stayed on the L5 side for 100 kyr. The two 2019 positions remain outside this test.
reproduce:
  command: python3 findings/followups/2025-nz546/code/rubin-only-orbit-check/audit.py
  files:
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/2025_NZ546.json
    label: SBDB snapshot for 2025 NZ546
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/audit.py
    label: Reproduction script
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/field_test.csv
    label: Nearest background alert by ellipse orientation
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/nz_test.csv
    label: L5 classification for the nominal orbit and 100 draws
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/residuals14.csv
    label: Alert held out of the fit
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/residuals15.csv
    label: Alert included in the fit
  - path: findings/followups/2025-nz546/code/rubin-only-orbit-check/rubin.json
    label: X05 and Fink measurements used for the fit and controls
  data_inputs: MPC get-obs, X05 observatory constants, Fink LSST conesearch, JPL SBDB and DE440s
plot:
  mode: timeseries
  x_label: Years from JD 2461200.5
  y_label: Relative mean longitude (deg)
  series:
  - label: Rubin-only nominal
    style: line
    color: '#0284c7'
    points:
    - [0.0, 292.16278]
    - [500.0, 286.18741]
    - [1000.0, 281.8195]
    - [1500.0, 278.74422]
    - [2000.0, 276.63005]
    - [2500.0, 275.67125]
    - [3000.0, 276.21064]
    - [3500.0, 278.69927]
    - [4000.0, 283.20974]
    - [4500.0, 289.66046]
    - [5000.0, 297.57732]
    - [5500.0, 305.6855]
    - [6000.0, 312.644]
    - [6500.0, 317.47131]
    - [7000.0, 319.33193]
    - [7500.0, 317.8484]
    - [8000.0, 313.64723]
    - [8500.0, 307.88666]
    - [9000.0, 301.53701]
    - [9500.0, 295.21165]
    - [10000.0, 289.10375]
    - [10500.0, 283.3948]
    - [11000.0, 278.56307]
    - [11500.0, 275.20642]
    - [12000.0, 273.74433]
    - [12500.0, 274.42023]
    - [13000.0, 277.4649]
    - [13500.0, 282.86774]
    - [14000.0, 289.7645]
    - [14500.0, 297.13831]
    - [15000.0, 304.44125]
    - [15500.0, 311.10235]
    - [16000.0, 316.13479]
    - [16500.0, 318.84068]
    - [17000.0, 318.79625]
    - [17500.0, 315.79725]
    - [18000.0, 310.27855]
    - [18500.0, 303.09219]
    - [19000.0, 295.20687]
    - [19500.0, 287.47833]
    - [20000.0, 280.67177]
    - [20500.0, 275.4541]
    - [21000.0, 272.26285]
    - [21500.0, 271.43007]
    - [22000.0, 273.22761]
    - [22500.0, 277.24839]
    - [23000.0, 282.62099]
    - [23500.0, 288.79552]
    - [24000.0, 295.72562]
    - [24500.0, 303.10725]
    - [25000.0, 310.31011]
    - [25500.0, 316.57775]
    - [26000.0, 320.42104]
    - [26500.0, 320.59615]
    - [27000.0, 316.90685]
    - [27500.0, 310.23456]
    - [28000.0, 302.0256]
    - [28500.0, 293.47462]
    - [29000.0, 285.46196]
    - [29500.0, 278.73427]
    - [30000.0, 274.12506]
    - [30500.0, 272.15496]
    - [31000.0, 272.53902]
    - [31500.0, 274.5763]
    - [32000.0, 277.82502]
    - [32500.0, 282.32833]
    - [33000.0, 288.13148]
    - [33500.0, 295.05283]
    - [34000.0, 303.00098]
    - [34500.0, 311.11047]
    - [35000.0, 317.71664]
    - [35500.0, 321.20892]
    - [36000.0, 320.64507]
    - [36500.0, 316.15277]
    - [37000.0, 308.81988]
    - [37500.0, 300.14203]
    - [38000.0, 291.65188]
    - [38500.0, 284.59543]
    - [39000.0, 279.59012]
    - [39500.0, 276.57737]
    - [40000.0, 275.10864]
    - [40500.0, 274.84589]
    - [41000.0, 275.9359]
    - [41500.0, 278.59749]
    - [42000.0, 282.83625]
    - [42500.0, 288.77456]
    - [43000.0, 296.44933]
    - [43500.0, 304.86357]
    - [44000.0, 312.54509]
    - [44500.0, 318.15013]
    - [45000.0, 320.4154]
    - [45500.0, 318.73834]
    - [46000.0, 313.84791]
    - [46500.0, 307.2464]
    - [47000.0, 300.22942]
    - [47500.0, 293.63462]
    - [48000.0, 287.87762]
    - [48500.0, 283.09738]
    - [49000.0, 279.34157]
    - [49500.0, 276.76623]
    - [50000.0, 275.6133]
    - [50500.0, 276.09015]
    - [51000.0, 278.47095]
    - [51500.0, 283.1699]
    - [52000.0, 289.83609]
    - [52500.0, 297.51811]
    - [53000.0, 305.23024]
    - [53500.0, 311.97408]
    - [54000.0, 316.64863]
    - [54500.0, 318.60854]
    - [55000.0, 317.81718]
    - [55500.0, 314.35714]
    - [56000.0, 308.85864]
    - [56500.0, 302.28192]
    - [57000.0, 295.39889]
    - [57500.0, 288.77846]
    - [58000.0, 282.94363]
    - [58500.0, 278.2526]
    - [59000.0, 274.93134]
    - [59500.0, 273.40612]
    - [60000.0, 274.3869]
    - [60500.0, 277.9126]
    - [61000.0, 283.28983]
    - [61500.0, 289.79897]
    - [62000.0, 296.97144]
    - [62500.0, 304.16317]
    - [63000.0, 310.63329]
    - [63500.0, 315.96412]
    - [64000.0, 319.0961]
    - [64500.0, 319.0484]
    - [65000.0, 315.79922]
    - [65500.0, 310.09942]
    - [66000.0, 302.92224]
    - [66500.0, 295.12384]
    - [67000.0, 287.44258]
    - [67500.0, 280.58238]
    - [68000.0, 275.32402]
    - [68500.0, 272.45259]
    - [69000.0, 272.21357]
    - [69500.0, 274.19994]
    - [70000.0, 277.79344]
    - [70500.0, 282.66579]
    - [71000.0, 288.67587]
    - [71500.0, 295.48213]
    - [72000.0, 302.89574]
    - [72500.0, 310.44708]
    - [73000.0, 316.79078]
    - [73500.0, 320.51754]
    - [74000.0, 320.56401]
    - [74500.0, 316.71443]
    - [75000.0, 309.80183]
    - [75500.0, 301.16428]
    - [76000.0, 292.19426]
    - [76500.0, 284.24085]
    - [77000.0, 278.31602]
    - [77500.0, 274.70222]
    - [78000.0, 273.16436]
    - [78500.0, 273.36405]
    - [79000.0, 275.12288]
    - [79500.0, 278.31124]
    - [80000.0, 282.76041]
    - [80500.0, 288.50683]
    - [81000.0, 295.89527]
    - [81500.0, 304.19696]
    - [82000.0, 312.18132]
    - [82500.0, 318.42167]
    - [83000.0, 321.27745]
    - [83500.0, 319.77368]
    - [84000.0, 314.50778]
    - [84500.0, 307.19452]
    - [85000.0, 299.37508]
    - [85500.0, 292.05119]
    - [86000.0, 285.86598]
    - [86500.0, 281.18121]
    - [87000.0, 277.99805]
    - [87500.0, 276.21801]
    - [88000.0, 275.84415]
    - [88500.0, 276.85063]
    - [89000.0, 279.29399]
    - [89500.0, 283.68943]
    - [90000.0, 290.10871]
    - [90500.0, 297.8417]
    - [91000.0, 305.9457]
    - [91500.0, 313.1154]
    - [92000.0, 317.87225]
    - [92500.0, 319.33313]
    - [93000.0, 317.64445]
    - [93500.0, 313.29121]
    - [94000.0, 307.1625]
    - [94500.0, 300.33964]
    - [95000.0, 293.76633]
    - [95500.0, 287.97709]
    - [96000.0, 283.13869]
    - [96500.0, 279.31602]
    - [97000.0, 276.61889]
    - [97500.0, 275.30502]
    - [98000.0, 276.00463]
    - [98500.0, 279.11746]
    - [99000.0, 284.32576]
    - [99500.0, 291.06886]
    - [100000.0, 298.60128]
---

## Findings

The 14 X05 measurements from July 2025 predict a broad ellipse for 6 July 2026. I fitted a Cartesian state using DE440s, light time, a 0.05 arcsecond floor per coordinate and the reported MPC errors. With the alert held out, the prediction misses it by 67.3 arcseconds. The linearized one-sigma axes are 237 and 6.7 arcseconds. The offset lies mostly along the long axis, giving a Mahalanobis distance of 0.29. **That number is dimensionless.** The 0.29 arcsecond offset in the parent uses extra DECam data.

Fink returned 93 alerts within 15 arcminutes in the 0.1-day window starting at MJD 61227.25, all from visit 2026070500682. Only diaSource 170631102050336863 was within the three-sigma ellipse. The next closest scored 3.75. After excluding the proposed match, rotating the ellipse in one-degree steps gave 12/359 orientations with another source within one sigma. These correlated controls describe this visit only. They cannot calibrate a chance coincidence across the full search.

Including that alert at 0.1 arcsecond per coordinate gives barycentric a = 30.194 au, e = 0.04035 and i = 18.400° at JD 2461200.5 TDB. Across 100 linear covariance draws the standard deviation in a is 0.093 au. A 0.4-year WHFast run with the giant planets sampled every 100 years gave a nominal angle of 271.4–321.5°. I required 180° < φ < 360° throughout and at least three maxima with 5° prominence and 4 kyr spacing. The nominal and 92/100 draws passed over 100 kyr.

The result depends on the identification. I could not check the withheld 2019 positions, their prediction or the billion-year ensemble. The published fit command also needs an alert argument and an existing fit JSON. This standalone route starts from the catalogued orbit. Set REFETCH=1 to request fresh MPC and Fink data with curl. The snapshot retains the rows and columns used here.

## Reproduction

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, jplephem 2.24, REBOUND 4.6.0, pyerfa 2.0.1.5. Run the command above from the repository root. The script writes a new results directory. This is an AI-assisted reanalysis by the original submitter (@ncvedi).
