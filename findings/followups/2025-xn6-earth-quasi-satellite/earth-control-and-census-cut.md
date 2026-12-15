---
parent: 2025-xn6-earth-quasi-satellite
id: earth-control-and-census-cut
title: A new covariance sample supports the Earth quasi-satellite candidate and corrects the census timeline
kind: correction
author: Neil Chaturvedi (@ncvedi)
date: '2026-12-15'
summary: The nominal turns recur near 2100 and 2182. 67/100 draws pass with Earth and Moon, versus 0/100 without their gravity. The January 2026 census postdates the discovery and used H ≤ 27.
reproduce:
  command: python3 findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/audit.py
  files:
  - path: findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/2025_XN6.json
    label: SBDB snapshot for 2025 XN6
  - path: findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/2025_XN6_off0_flags.csv
    label: Massless control flags
  - path: findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/2025_XN6_on0_flags.csv
    label: Full gravity flags
  - path: findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/469219.json
    label: SBDB snapshot for 469219
  - path: findings/followups/2025-xn6-earth-quasi-satellite/code/earth-control-and-census-cut/audit.py
    label: Reproduction script
  data_inputs: JPL SBDB orbit 3 for 2025 XN6, 469219 Kamoʻoalewa, DE440s and Fenucci et al. Table 1
plot:
  mode: timeseries
  x_label: Year
  y_label: Relative mean longitude (deg)
  series:
  - label: Full gravity
    style: line
    color: '#0284c7'
    points:
    - [2025.964, -47.91863]
    - [2028.964, -42.61711]
    - [2031.964, -39.689]
    - [2034.964, -37.28003]
    - [2037.964, -34.61854]
    - [2040.964, -31.16761]
    - [2043.964, -27.33002]
    - [2046.964, -23.12856]
    - [2049.964, -18.73008]
    - [2052.964, -14.32698]
    - [2055.964, -9.83022]
    - [2058.964, -5.55248]
    - [2061.964, -0.75056]
    - [2064.964, 4.05882]
    - [2067.964, 8.93123]
    - [2070.964, 13.69671]
    - [2073.964, 18.11562]
    - [2076.964, 22.31486]
    - [2079.964, 25.95534]
    - [2082.964, 29.6625]
    - [2085.964, 33.09296]
    - [2088.964, 36.26221]
    - [2091.964, 38.95282]
    - [2094.964, 40.9848]
    - [2097.964, 42.29049]
    - [2100.964, 42.61162]
    - [2103.964, 41.96609]
    - [2106.964, 40.50377]
    - [2109.964, 38.26885]
    - [2112.964, 35.52075]
    - [2115.964, 32.34574]
    - [2118.964, 28.94139]
    - [2121.964, 25.74058]
    - [2124.964, 22.36647]
    - [2127.964, 18.53517]
    - [2130.964, 14.41774]
    - [2133.964, 10.22831]
    - [2136.964, 5.97921]
    - [2139.964, 1.96826]
    - [2142.964, -1.86436]
    - [2145.964, -5.87233]
    - [2148.964, -10.04922]
    - [2151.964, -14.10502]
    - [2154.964, -18.09994]
    - [2157.964, -21.77308]
    - [2160.964, -24.94847]
    - [2163.964, -28.01853]
    - [2166.964, -31.18785]
    - [2169.964, -34.16777]
    - [2172.964, -36.76849]
    - [2175.964, -38.84734]
    - [2178.964, -40.15846]
    - [2181.964, -40.67708]
    - [2184.964, -40.22154]
    - [2187.964, -38.8462]
    - [2190.964, -36.80891]
    - [2193.964, -34.15101]
    - [2196.964, -31.06779]
    - [2199.964, -27.7386]
    - [2202.964, -24.15003]
    - [2205.964, -19.80804]
    - [2208.964, -10.02069]
    - [2211.964, -0.18557]
    - [2214.964, 9.64927]
    - [2217.964, 19.3947]
    - [2220.964, 29.03087]
    - [2223.964, 38.86977]
    - [2226.964, 50.76629]
  - label: Massless Earth and Moon
    style: line
    color: '#ea580c'
    points:
    - [2025.964, -47.91863]
    - [2028.964, -43.83749]
    - [2031.964, -38.02962]
    - [2034.964, -34.20184]
    - [2037.964, -31.21636]
    - [2040.964, -25.45648]
    - [2043.964, -21.05289]
    - [2046.964, -17.42341]
    - [2049.964, -11.6287]
    - [2052.964, -6.7]
    - [2055.964, -3.09131]
    - [2058.964, 2.22914]
    - [2061.964, 7.14404]
    - [2064.964, 10.1259]
    - [2067.964, 14.80861]
    - [2070.964, 20.54682]
    - [2073.964, 24.33448]
    - [2076.964, 29.40815]
    - [2079.964, 35.68481]
    - [2082.964, 39.69826]
    - [2085.964, 44.37538]
    - [2088.964, 50.41215]
    - [2091.964, 53.96588]
    - [2094.964, 57.36807]
    - [2097.964, 63.11657]
    - [2100.964, 66.96292]
    - [2103.964, 70.71153]
    - [2106.964, 76.70255]
    - [2109.964, 81.1126]
    - [2112.964, 84.74642]
    - [2115.964, 90.39926]
    - [2118.964, 94.81984]
    - [2121.964, 97.84297]
    - [2124.964, 102.6249]
    - [2127.964, 107.99514]
    - [2130.964, 111.64483]
    - [2133.964, 117.12174]
    - [2136.964, 123.13836]
    - [2139.964, 126.96783]
    - [2142.964, 132.14387]
    - [2145.964, 138.19038]
    - [2148.964, 141.47918]
    - [2151.964, 145.45336]
    - [2154.964, 151.08703]
    - [2157.964, 154.60044]
    - [2160.964, 158.67921]
    - [2163.964, 164.82824]
    - [2166.964, 168.85118]
    - [2169.964, 172.76142]
    - [2172.964, 178.73378]
    - [2175.964, -177.19367]
    - [2178.964, -173.96031]
    - [2181.964, -169.01182]
    - [2184.964, -164.29941]
    - [2187.964, -160.79037]
    - [2190.964, -155.08244]
    - [2193.964, -149.58054]
    - [2196.964, -145.95007]
    - [2199.964, -140.48431]
    - [2202.964, -134.70703]
    - [2205.964, -131.58943]
    - [2208.964, -127.02925]
    - [2211.964, -121.66666]
    - [2214.964, -118.2828]
    - [2217.964, -113.70354]
    - [2220.964, -107.45586]
    - [2223.964, -103.63082]
    - [2226.964, -99.19753]
---

## Findings

I integrated the nominal and 100 new JPL covariance draws for 280 years from the December 2025 covariance epoch with Newtonian IAS15, the eight planets, a separate Moon and Pluto. I sampled every 0.2 years and measured heliocentric mean longitude relative to the Earth–Moon barycentre. I looked for a positive maximum and negative minimum with ≥2° prominence after one-year smoothing inside the continuous ±60° interval containing December 2026.

The nominal turns were +42.6° in 2100.4 and −40.7° in 2182.2. The control 469219 Kamoʻoalewa also passed. Of the random draws, 67/100 passed, versus 0/100 with Earth and Moon massless. Changing the cut to 50°, 75° or 90° gave the same counts. The original 339/501 is consistent with this smaller sample. These are model-dependent fractions from an eight-day arc. The integration starts after the 2025 flyby and does not establish the cause of entry.

**Census correction.** The discovery on 15 December 2025 predates the 16 January 2026 extraction in [Fenucci et al., Table 1](https://arxiv.org/html/2605.27683v1#S5.T1). The authors selected H ≤ 27. With H = 29.20 the object is too faint for that selection. The earlier November 2025 snapshot is a different case. Absence from the January list cannot establish priority. A recovery would be the most useful discriminant.

## Reproduction

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, jplephem 2.24, REBOUND 4.6.0. Run the command above from the repository root. The script writes a new results directory. This is an AI-assisted reanalysis by the original submitter (@ncvedi).
