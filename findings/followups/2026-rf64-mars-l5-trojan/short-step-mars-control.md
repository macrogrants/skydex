---
parent: 2026-rf64-mars-l5-trojan
id: short-step-mars-control
title: A shorter integration step recovers the Mars L5 signal for 2026 RF64
kind: follow-up
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: A 3-day WHFast integration gives 31/32 L5 classifications with Mars and 0/32 with massless Mars. Eureka passes the same positive control. The 33-day observation arc remains the main limitation.
reproduce:
  command: python3 findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/audit.py
  files:
  - path: findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/2026_RF64.json
    label: SBDB snapshot for 2026 RF64
  - path: findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/2026_RF64_off3_flags.csv
    label: Massless control flags
  - path: findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/2026_RF64_on3_flags.csv
    label: Full gravity flags
  - path: findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/5261.json
    label: SBDB snapshot for 5261
  - path: findings/followups/2026-rf64-mars-l5-trojan/code/short-step-mars-control/audit.py
    label: Reproduction script
  data_inputs: JPL SBDB covariances for 2026 RF64 and 5261 Eureka, DE440s states and DE440 GMs
plot:
  mode: timeseries
  x_label: Year
  y_label: Relative mean longitude (deg)
  series:
  - label: With Mars
    style: line
    color: '#0284c7'
    points:
    - [1226.695, -85.33121]
    - [1266.695, -83.55647]
    - [1306.695, -81.37371]
    - [1346.695, -78.37438]
    - [1386.695, -74.3052]
    - [1426.695, -69.46429]
    - [1466.695, -65.3322]
    - [1506.695, -61.7507]
    - [1546.695, -58.8744]
    - [1586.695, -56.98725]
    - [1626.695, -55.32954]
    - [1666.695, -53.82324]
    - [1706.695, -53.0228]
    - [1746.695, -53.15064]
    - [1786.695, -54.04825]
    - [1826.695, -55.58309]
    - [1866.695, -57.26119]
    - [1906.695, -60.93504]
    - [1946.695, -64.2147]
    - [1986.695, -65.81146]
    - [2026.695, -69.16814]
    - [2066.695, -73.24517]
    - [2106.695, -75.2619]
    - [2146.695, -77.25241]
    - [2186.695, -80.02331]
    - [2226.695, -81.1078]
    - [2266.695, -82.41146]
    - [2306.695, -82.90727]
    - [2346.695, -83.19238]
    - [2386.695, -82.7341]
    - [2426.695, -81.68351]
    - [2466.695, -80.38146]
    - [2506.695, -78.92761]
    - [2546.695, -76.54761]
    - [2586.695, -73.3582]
    - [2626.695, -69.48324]
    - [2666.695, -64.33188]
    - [2706.695, -58.96584]
    - [2746.695, -54.73132]
    - [2786.695, -51.94218]
    - [2826.695, -50.76948]
    - [2866.695, -50.54709]
    - [2906.695, -50.57315]
    - [2946.695, -52.74492]
    - [2986.695, -55.41829]
    - [3026.695, -57.51731]
    - [3066.695, -61.42427]
    - [3106.695, -67.37953]
    - [3146.695, -74.90165]
    - [3186.695, -84.59673]
    - [3226.695, -93.46617]
    - [3266.695, -99.12739]
    - [3306.695, -102.04014]
    - [3346.695, -105.06631]
    - [3386.695, -109.31711]
  - label: Massless Mars
    style: line
    color: '#ea580c'
    points:
    - [1226.695, -7.31124]
    - [1266.695, -9.78437]
    - [1306.695, -13.92147]
    - [1346.695, -17.60432]
    - [1386.695, -19.15048]
    - [1426.695, -22.24264]
    - [1466.695, -26.57179]
    - [1506.695, -29.59109]
    - [1546.695, -31.58659]
    - [1586.695, -35.19413]
    - [1626.695, -39.52134]
    - [1666.695, -41.91566]
    - [1706.695, -43.81208]
    - [1746.695, -47.9767]
    - [1786.695, -51.67458]
    - [1826.695, -53.77887]
    - [1866.695, -56.57733]
    - [1906.695, -60.85054]
    - [1946.695, -64.26052]
    - [1986.695, -65.8496]
    - [2026.695, -69.16814]
    - [2066.695, -73.3249]
    - [2106.695, -75.63666]
    - [2146.695, -77.92947]
    - [2186.695, -81.99181]
    - [2226.695, -85.76496]
    - [2266.695, -87.77335]
    - [2306.695, -90.38476]
    - [2346.695, -94.62579]
    - [2386.695, -97.51822]
    - [2426.695, -99.22146]
    - [2466.695, -102.92272]
    - [2506.695, -107.01222]
    - [2546.695, -109.37658]
    - [2586.695, -111.68747]
    - [2626.695, -115.71223]
    - [2666.695, -119.33481]
    - [2706.695, -120.88448]
    - [2746.695, -123.99112]
    - [2786.695, -128.24868]
    - [2826.695, -131.15306]
    - [2866.695, -133.17016]
    - [2906.695, -136.84693]
    - [2946.695, -141.0283]
    - [2986.695, -143.1629]
    - [3026.695, -145.29001]
    - [3066.695, -149.53537]
    - [3106.695, -152.96924]
    - [3146.695, -155.07849]
    - [3186.695, -158.09217]
    - [3226.695, -162.33929]
    - [3266.695, -165.49922]
    - [3306.695, -167.16962]
    - [3346.695, -170.64867]
    - [3386.695, -174.63029]
---

## Findings

I sampled JPL orbit 5 at the covariance epoch, using 32 new correlated Gaussian draws and a separate nominal trajectory. I integrated ±3,000 years with the Sun and eight planet systems, sampling every five years. The otherwise identical comparison sets Mars’s mass to zero.

I used the continuous interval around the present with −180° < φ < 0°, where φ is the difference in heliocentric mean longitude. I required at least four extrema of the 150-year running mean with 3° prominence and median spacing of at least 450 years. The nominal trajectory passed with Mars and failed without it. The random draws gave 31/32 and 0/32 respectively. The known L5 Trojan 5261 Eureka passed with Mars and failed in the massless control.

Between 1600 and 2500 the sampled nominal angle spans 276.5–307.1° when expressed on the 0–360° scale. The present L5 interpretation is well supported under the assumed orbit. Only 20 observations entered the JPL fit over 33 days. This limited experiment cannot verify the long residence times, an origin outside the Eureka family or a recovery deadline. A second apparition would be more informative than more draws from the same covariance.

## Reproduction

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, jplephem 2.24, REBOUND 4.6.0. Run the command above from the repository root. The script writes a new results directory. This is an AI-assisted reanalysis by the original submitter (@ncvedi).
