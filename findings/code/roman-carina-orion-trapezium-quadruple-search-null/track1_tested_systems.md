# Track 1: catalogued systems inside the Roman release image tested with Gaia DR3

Every 4-component set that could be matched to four distinct Gaia DR3 sources, with the outcome of each test.

Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based (x = column, y = row from the top) in the 45680 x 28406 release image, for positions propagated to 2026.81, through the refined WCS (rms 0.11 px = 12 mas per star). Masses are approximate main-sequence values (method in code/trapezium/photom.py; pre-main-sequence stars are over-estimated). RUWE >= 1.4 is marked (!). Nothing here shows a system is bound: passing means consistent with common distance and motion within the stated errors.

### 1. WDS 10358-5814 (A,B,C,D)
**Status:** catalogued quadruple: fails

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.432 +/- 0.014 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 2.42" (5686 AU), d_max = 15.39" (36159 AU); d6/d1 = 6.36, d2/d1 = 1.46; tier -
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.718; R4 = 7.91"
- Kinematics: chi2 = 18.0 for 9 dof (p = 0.0346), proper-motion-only chi2 = 10.1 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.432, -7.405, 3.460)
- Isolation (strict, all 5/6-parameter neighbours): 1 co-moving within 2.5 R4; annulus count 61 -> lambda = 0.459, P_false = P(N>=3) = 0.011 (P(N>=4) = 0.0013)
- Isolation (variant B, quality-matched neighbours only): 1 within 2.5 R4; annulus 61; P_false = 0.011. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 26 Gaia sources of any kind)
- **Fails:** G2: d6/d1 = 6.36 (d2/d1 = 1.46): hierarchical; G3: d6 = 15.39" > 15"; I1: 1 co-moving neighbour(s) within 2.5 R4; F1: P_false = 1.1e-02
- Novelty audit: WDS rows within 30" of the centroid: 3, within 3" of a member: 4; MSC: 0; Abt & Corbally 2000: 0; Salukvadze (within 3'): 0; El-Badry+ 2021: 0 pair(s) within 30", 0 containing a member (CfA mirror); SIMBAD objects within 30": 39 (types *, El?, X, Y*?, bC*); SIMBAD parents of the members: Cl VDBH   99 [OpC]; NGC  3293 [OpC]; [ABB2014] WISE G285.808+00.106 [HII]; membership/YSO catalogue rows within 3" of a member: HuntReffert2023 2, GoepplPreibisch2022 3, Goeppl2025 2, ChandraNGC3293 4
- Roman pixels: A: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 5.84 px; B: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 4.23 px; C: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 2.80 px; D: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 1.85 px; release raster: display-clipped cores for A,B,C,D

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5351447238444357760 | 158.9439557 | -58.2366617 | 35613.4 | 22587.0 | 0.484 +/- 0.025 | -7.419 +/- 0.028 | 3.312 +/- 0.026 | 19.0 | 7.58 | 0.17 | 1.01 | >2.8 (B9V or earlier) | n/a | CD-57  3348 [*] |
| B | 5351447234127452672 | 158.9509809 | -58.2379234 | 35552.2 | 22474.7 | 0.421 +/- 0.021 | -7.619 +/- 0.023 | 3.462 +/- 0.020 | 20.2 | 9.32 | 0.05 | 0.88 | >2.8 (B9V or earlier) | n/a | MCW 1182 [bC*] |
| C | 5351447238427079936 | 158.9517225 | -58.2373763 | 35567.7 | 22459.1 | 0.417 +/- 0.042 | -7.649 +/- 0.046 | 3.593 +/- 0.034 | 10.1 | 11.46 | nan | 0.87 | >2.8 (B9V or earlier) | n/a | GES J10354845-5814145 [*] |
| D | 5351447238427051136 | 158.9442596 | -58.2356929 | 35643.8 | 22576.4 | 0.375 +/- 0.036 | -6.959 +/- 0.043 | 3.479 +/- 0.031 | 10.4 | 13.25 | nan | 0.93 | n/a | n/a | CXONGC3293 J103546.62-581408.3 [*] |

### 2. WDS 10374-5837 (A,B,C,D)
**Status:** informational: top-level components of a system with 6 catalogued components: fails

- Distance: 2350 pc (2350 pc adopted (mean parallax 0.385 +/- 0.007 mas is inside the 0.35-0.50 mas Carina window))
- Separations: d_min = 5.35" (12569 AU), d_max = 18.43" (43301 AU); d6/d1 = 3.45, d2/d1 = 2.46; tier -
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.265; R4 = 11.32"
- Kinematics: chi2 = 19.7 for 9 dof (p = 0.0196), proper-motion-only chi2 = 1.0 for 6 dof; floor 0.180 mas/yr; mean (plx, pmra, pmdec) = (0.385, -7.165, 2.829)
- Isolation (strict, all 5/6-parameter neighbours): 2 co-moving within 2.5 R4; annulus count 10 -> lambda = 0.081, P_false = P(N>=3) = 8.5e-05 (P(N>=4) = 1.7e-06)
- Isolation (variant B, quality-matched neighbours only): 2 within 2.5 R4; annulus 8; P_false = 4.7e-05. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 64 Gaia sources of any kind)
- **Fails:** G2: d6/d1 = 3.45 (d2/d1 = 2.46): hierarchical; G3: d6 = 18.43" > 15"; I1: 2 co-moving neighbour(s) within 2.5 R4
- Novelty audit: WDS rows within 30" of the centroid: 6, within 3" of a member: 6; MSC: 2; Abt & Corbally 2000: 0; Salukvadze (within 3'): 0; El-Badry+ 2021: 0 pair(s) within 30", 0 containing a member (CfA mirror); SIMBAD objects within 30": 24 (types *, **, OpC, X, Y*?); SIMBAD parents of the members: Cl Alessi    5 [OpC]; HD  92206 [**]; NGC  3324 [OpC]; [ABB2014] WISE G286.260-00.155 [HII]; membership/YSO catalogue rows within 3" of a member: HuntReffert2023 3, GoepplPreibisch2022 2, Goeppl2025 3, ChandraGum31 4
- Roman pixels: A: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 5.19 px; B: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 4.41 px; C: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 2.60 px; D: core flagged SATURATED in 8 of 8 filters (L2), median centroid offset 1.84 px; release raster: display-clipped cores for A,B,C,D

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5350671494307479808 | 159.3427738 | -58.6230021 | 21980.2 | 18036.7 | 0.388 +/- 0.022 | -7.290 +/- 0.024 | 2.814 +/- 0.024 | 17.9 | 8.11 | 0.32 | 0.93 | >2.8 (B9V or earlier) | n/a | HD  92206A [*] |
| B | 5350671498620168448 | 159.3456266 | -58.6230317 | 21970.8 | 17989.0 | 0.439 +/- 0.015 | -7.176 +/- 0.018 | 2.844 +/- 0.017 | 29.4 | 9.01 | 0.39 | 0.98 | >2.8 (B9V or earlier) | n/a | HD  92206B [*] |
| C | 5350671498628525824 | 159.3411158 | -58.6194391 | 22100.0 | 18044.0 | 0.358 +/- 0.014 | -7.137 +/- 0.015 | 2.867 +/- 0.015 | 25.8 | 11.65 | 0.44 | 0.83 | >2.8 (B9V or earlier) | n/a | NGC  3324    19 [*] |
| D | 5350671494313891584 | 159.3358499 | -58.6235662 | 21982.7 | 18156.1 | 0.368 +/- 0.013 | -7.057 +/- 0.014 | 2.794 +/- 0.015 | 28.7 | 12.71 | 0.54 | 1.04 | >2.8 (B9V or earlier) | n/a | UCAC3 63-108581 [*] |
