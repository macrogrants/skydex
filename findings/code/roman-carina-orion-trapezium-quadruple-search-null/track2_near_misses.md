# Track 2: nearest misses (NOT candidates)

Quartets that pass the geometric and kinematic cuts but fail isolation and/or the Poisson test, ordered by how little they fail. They are listed to show what the search rejects, not as candidates.

Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based (x = column, y = row from the top) in the 45680 x 28406 release image, for positions propagated to 2026.81, through the refined WCS (rms 0.11 px = 12 mas per star). Masses are approximate main-sequence values (method in code/trapezium/photom.py; pre-main-sequence stars are over-estimated). RUWE >= 1.4 is marked (!). Nothing here shows a system is bound: passing means consistent with common distance and motion within the stated errors.

### 1. NM-1
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.415 +/- 0.010 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 4.41" (10358 AU), d_max = 11.07" (26007 AU); d6/d1 = 2.51, d2/d1 = 1.35; tier P
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.303; R4 = 6.22"
- Kinematics: chi2 = 13.0 for 9 dof (p = 0.163), proper-motion-only chi2 = 2.9 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.415, -7.729, 3.391)
- Isolation (strict, all 5/6-parameter neighbours): 0 co-moving within 2.5 R4; annulus count 34 -> lambda = 0.259, P_false = P(N>=3) = 0.0024 (P(N>=4) = 0.00015)
- Isolation (variant B, quality-matched neighbours only): 0 within 2.5 R4; annulus 33; P_false = 0.0022. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 15 Gaia sources of any kind)
- **Fails:** F1: P_false = 0.0024 >= 1e-3 (annulus count 34)
- Novelty audit: WDS rows within 30" of the centroid: 0, within 3" of a member: 0; MSC: 0; Abt & Corbally 2000: 0; Salukvadze (within 3'): 0; El-Badry+ 2021: 0 pair(s) within 30", 0 containing a member (CfA mirror); SIMBAD objects within 30": 33 (types *, V*, X, Y*?); SIMBAD parents of the members: NGC  3293 [OpC]; membership/YSO catalogue rows within 3" of a member: HuntReffert2023 3, GoepplPreibisch2022 1
- Roman pixels: A: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 2.17 px; B: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 1.93 px; C: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 1.84 px; D: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 0.39 px; release raster: display-clipped cores for A,B,C,D

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351446963566469504 | 158.9909184 | -58.2508151 | 35019.5 | 21868.6 | 0.466 +/- 0.020 | -7.877 +/- 0.022 | 3.543 +/- 0.019 | 23.8 | 12.84 | 0.32 | 1.11 | >2.8 (B9V or earlier) | n/a | Cl* NGC 3293    BVC     117 [*] |
| B | 5351446963566466560 | 158.9877738 | -58.2508456 | 35027.7 | 21922.1 | 0.396 +/- 0.017 | -7.602 +/- 0.018 | 3.271 +/- 0.018 | 22.8 | 13.17 | 0.28 | 1.12 | 2.7 (Gaia CMD) | 0.9 | 2MASS J10355709-5815031 [Y*?] |
| C | 5351446963571503488 | 158.9877384 | -58.2520698 | 34988.4 | 21929.5 | 0.386 +/- 0.023 | -7.696 +/- 0.024 | 3.467 +/- 0.022 | 16.7 | 13.80 | 0.34 | 0.97 | 1.9 (Gaia CMD) | 0.6 | Cl* NGC 3293      B     168 [V*] |
| D | 5351446963566470656 | 158.9878380 | -58.2489962 | 35087.2 | 21910.7 | 0.401 +/- 0.027 | -7.741 +/- 0.027 | 3.284 +/- 0.026 | 14.8 | 14.95 | 0.68 | 1.06 | 1.6 (Gaia CMD) | 0.7 | 2MASS J10355709-5814565 [Y*?] |

### 2. NM-2
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.395 +/- 0.012 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 4.23" (9933 AU), d_max = 9.22" (21677 AU); d6/d1 = 2.18, d2/d1 = 1.11; tier P
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.325; R4 = 5.46"
- Kinematics: chi2 = 6.5 for 9 dof (p = 0.691), proper-motion-only chi2 = 3.0 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.395, -7.573, 3.367)
- Isolation (strict, all 5/6-parameter neighbours): 0 co-moving within 2.5 R4; annulus count 36 -> lambda = 0.274, P_false = P(N>=3) = 0.0028 (P(N>=4) = 0.00019)
- Isolation (variant B, quality-matched neighbours only): 0 within 2.5 R4; annulus 36; P_false = 0.0028. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 6 Gaia sources of any kind)
- **Fails:** F1: P_false = 0.0028 >= 1e-3 (annulus count 36)
- Novelty audit: WDS rows within 30" of the centroid: 3, within 3" of a member: 0; MSC: 0; Abt & Corbally 2000: 0; Salukvadze (within 3'): 0; El-Badry+ 2021: 0 pair(s) within 30", 0 containing a member (CfA mirror); SIMBAD objects within 30": 29 (types *, El?, X, Y*?, bC*, s*r); SIMBAD parents of the members: NGC  3293 [OpC]; [ABB2014] WISE G285.808+00.106 [HII]; membership/YSO catalogue rows within 3" of a member: HuntReffert2023 4, GoepplPreibisch2022 1, Goeppl2025 1, ChandraNGC3293 2
- Roman pixels: A: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 3.29 px; B: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 1.77 px; C: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 0.81 px; D: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 0.74 px; release raster: display-clipped cores for A,B,C,D

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351447204084953088 | 158.9359736 | -58.2417499 | 35472.6 | 22750.7 | 0.358 +/- 0.025 | -7.561 +/- 0.026 | 3.405 +/- 0.026 | 14.3 | 11.18 | 0.09 | 0.92 | >2.8 (B9V or earlier) | n/a | V* V438 Car [El?] |
| B | 5351447204067256576 | 158.9383644 | -58.2414261 | 35476.1 | 22708.3 | 0.413 +/- 0.032 | -7.415 +/- 0.030 | 3.304 +/- 0.028 | 12.7 | 13.87 | 0.52 | 1.60 (!) | 2.3 (Gaia CMD) | 1.4 | Cl* NGC 3293      B     190 [Y*?] |
| C | 5351447204067269888 | 158.9403784 | -58.2409212 | 35486.5 | 22671.4 | 0.416 +/- 0.021 | -7.532 +/- 0.021 | 3.280 +/- 0.018 | 20.1 | 13.95 | 0.40 | 1.08 | 1.9 (Gaia CMD) | 0.8 | Cl* NGC 3293      B     189 [*] |
| D | 5351447204084603008 | 158.9406683 | -58.2424276 | 35437.1 | 22674.8 | 0.390 +/- 0.020 | -7.785 +/- 0.022 | 3.483 +/- 0.017 | 19.0 | 14.04 | 0.36 | 0.97 | 1.9 (Gaia CMD) | 0.6 | Cl* NGC 3293      B     185 [*] |

### 3. NM-3
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.401 +/- 0.011 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 6.67" (15684 AU), d_max = 14.95" (35138 AU); d6/d1 = 2.24, d2/d1 = 1.25; tier P
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.295; R4 = 8.00"
- Kinematics: chi2 = 3.4 for 9 dof (p = 0.947), proper-motion-only chi2 = 0.2 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.401, -7.718, 3.332)
- Isolation (strict, all 5/6-parameter neighbours): 1 co-moving within 2.5 R4; annulus count 64 -> lambda = 0.481, P_false = P(N>=3) = 0.013 (P(N>=4) = 0.0015)
- Isolation (variant B, quality-matched neighbours only): 1 within 2.5 R4; annulus 64; P_false = 0.013. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 18 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 1 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.013 >= 1e-3 (annulus count 64)

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351448544114492672 | 158.9787527 | -58.2164135 | 36164.7 | 21883.5 | 0.424 +/- 0.022 | -7.759 +/- 0.024 | 3.353 +/- 0.023 | 18.8 | 9.10 | -0.03 | 0.83 | >2.8 (B9V or earlier) | n/a | not queried |
| B | 5351448539797519104 | 158.9739153 | -58.2175661 | 36141.7 | 21972.1 | 0.371 +/- 0.023 | -7.667 +/- 0.026 | 3.311 +/- 0.020 | 16.5 | 13.92 | 0.27 | 1.10 | 1.9 (Gaia CMD) | 0.3 | not queried |
| C | 5351448544114490368 | 158.9801090 | -58.2181243 | 36105.5 | 21870.0 | 0.409 +/- 0.018 | -7.752 +/- 0.022 | 3.326 +/- 0.018 | 23.1 | 13.93 | 0.27 | 1.03 | 1.9 (Gaia CMD) | 0.3 | not queried |
| D | 5351448544114494592 | 158.9763135 | -58.2144837 | 36234.0 | 21914.2 | 0.390 +/- 0.029 | -7.711 +/- 0.037 | 3.337 +/- 0.029 | 13.6 | 14.42 | 0.45 | 1.59 (!) | 1.8 (Gaia CMD) | 0.3 | not queried |

### 4. NM-4
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.398 +/- 0.015 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 4.40" (10332 AU), d_max = 13.84" (32513 AU); d6/d1 = 3.15, d2/d1 = 1.78; tier S
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.249; R4 = 9.04"
- Kinematics: chi2 = 19.0 for 9 dof (p = 0.0255), proper-motion-only chi2 = 15.2 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.398, -7.732, 3.326)
- Isolation (strict, all 5/6-parameter neighbours): 6 co-moving within 2.5 R4; annulus count 99 -> lambda = 0.741, P_false = P(N>=3) = 0.039 (P(N>=4) = 0.007)
- Isolation (variant B, quality-matched neighbours only): 6 within 2.5 R4; annulus 95; P_false = 0.036. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 32 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 6 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.039 >= 1e-3 (annulus count 99)

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351447234127452672 | 158.9509809 | -58.2379234 | 35552.2 | 22474.7 | 0.421 +/- 0.021 | -7.619 +/- 0.023 | 3.462 +/- 0.020 | 20.2 | 9.32 | 0.05 | 0.88 | >2.8 (B9V or earlier) | n/a | not queried |
| B | 5351447238449349120 | 158.9437496 | -58.2373942 | 35590.4 | 22594.6 | 0.394 +/- 0.071 | -8.239 +/- 0.093 | 2.919 +/- 0.065 | 5.5 | 13.96 | nan | 2.65 (!) | n/a | n/a | not queried |
| C | 5351447238427038976 | 158.9454987 | -58.2393685 | 35521.6 | 22575.8 | 0.356 +/- 0.028 | -7.591 +/- 0.044 | 3.493 +/- 0.029 | 12.8 | 14.93 | 0.63 | 1.03 | 1.5 (Gaia CMD) | 0.4 | not queried |
| D | 5351447238444351232 | 158.9458652 | -58.2405745 | 35481.7 | 22576.3 | 0.400 +/- 0.034 | -7.556 +/- 0.037 | 3.427 +/- 0.032 | 11.7 | 15.25 | 0.92 | 1.01 | 1.9 (Gaia CMD) | 1.7 | not queried |

### 5. NM-5
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.395 +/- 0.013 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 3.93" (9234 AU), d_max = 11.08" (26035 AU); d6/d1 = 2.82, d2/d1 = 1.06; tier PR
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.290; R4 = 6.57"
- Kinematics: chi2 = 10.0 for 9 dof (p = 0.348), proper-motion-only chi2 = 6.6 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.395, -6.983, 2.848)
- Isolation (strict, all 5/6-parameter neighbours): 13 co-moving within 2.5 R4; annulus count 134 -> lambda = 1.000, P_false = P(N>=3) = 0.08 (P(N>=4) = 0.019)
- Isolation (variant B, quality-matched neighbours only): 2 within 2.5 R4; annulus 24; P_false = 0.00092. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 6 (of 38 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 13 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.08 >= 1e-3 (annulus count 134)

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5350671395549292672 | 159.3279276 | -58.6322748 | 21725.8 | 18338.9 | 0.394 +/- 0.014 | -7.072 +/- 0.016 | 2.837 +/- 0.016 | 28.3 | 14.01 | 0.61 | 1.01 | 2.3 (Gaia CMD) | 1.6 | not queried |
| B | 5350671391234672768 | 159.3292647 | -58.6303225 | 21784.7 | 18305.3 | 0.370 +/- 0.061 | -6.988 +/- 0.083 | 2.680 +/- 0.071 | 6.1 | 16.82 | 1.83 | 1.08 | 1.9 (Gaia CMD) | 4.2 | not queried |
| C | 5350671395549672192 | 159.3311349 | -58.6296896 | 21799.5 | 18270.3 | 0.493 +/- 0.128 | -6.999 +/- 0.200 | 3.158 +/- 0.145 | 3.9 | 17.83 | 2.02 | 1.09 | 1.3 (Gaia CMD) | 3.5 | not queried |
| D | 5350671464263616896 | 159.3273995 | -58.6298239 | 21806.3 | 18333.6 | 0.899 +/- 0.241 | -6.225 +/- 0.356 | 2.942 +/- 0.285 | 3.7 | 18.75 | 1.08 | 1.08 | n/a | n/a | not queried |

### 6. NM-6
**Status:** NEAR MISS - not a candidate under the pre-registered rules; also fails variant B

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.390 +/- 0.009 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 6.01" (14126 AU), d_max = 13.08" (30747 AU); d6/d1 = 2.18, d2/d1 = 1.03; tier PR
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.479; R4 = 8.31"
- Kinematics: chi2 = 16.6 for 9 dof (p = 0.0561), proper-motion-only chi2 = 0.9 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.390, -7.588, 3.389)
- Isolation (strict, all 5/6-parameter neighbours): 13 co-moving within 2.5 R4; annulus count 198 -> lambda = 1.474, P_false = P(N>=3) = 0.18 (P(N>=4) = 0.062)
- Isolation (variant B, quality-matched neighbours only): 4 within 2.5 R4; annulus 83; P_false = 0.025. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 4 (of 22 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 13 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.18 >= 1e-3 (annulus count 198)

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351446963566453248 | 158.9796375 | -58.2526872 | 34992.2 | 22070.4 | 0.394 +/- 0.023 | -7.610 +/- 0.024 | 3.443 +/- 0.023 | 17.1 | 12.91 | 0.22 | 1.02 | 2.8 (Gaia CMD) | 0.8 | not queried |
| B | 5351447032285927936 | 158.9748165 | -58.2512793 | 35051.7 | 22144.4 | 0.374 +/- 0.013 | -7.586 +/- 0.015 | 3.336 +/- 0.013 | 28.6 | 13.06 | 0.25 | 0.92 | 2.8 (Gaia CMD) | 0.9 | not queried |
| C | 5351447032285924352 | 158.9763844 | -58.2527309 | 35000.3 | 22125.8 | 0.412 +/- 0.016 | -7.447 +/- 0.018 | 3.442 +/- 0.016 | 25.1 | 13.65 | 0.30 | 0.94 | 2.0 (Gaia CMD) | 0.5 | not queried |
| D | 5351446959249557888 | 158.9813111 | -58.2501837 | 35068.0 | 22028.1 | 2.010 +/- 0.573 | -7.751 +/- 0.573 | 3.242 +/- 0.452 | 3.5 | 19.68 | 1.71 | 0.96 | 0.6 (Gaia CMD) | 0.0 | not queried |
