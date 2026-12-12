# Track 2, Orion field: nearest misses (NOT candidates)

Quartets that pass the geometric and kinematic cuts but fail isolation and/or the Poisson test, ordered by how little they fail (55 quartets pass K1/K1R in total; all of them have at least one co-moving neighbour within 2.5 R4).

Field: calibrated Roman WFI images of program 1083 (Orion Nebula region, 2026-10-08); there is no release raster. Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based detector pixels in the calibrated image named under each quartet, from that image's own gwcs (the pipeline aligns each exposure to Gaia; see REPORT.md for the reported rms). Distance = 1/(mean parallax). Masses are approximate main-sequence values from Gaia photometry at that distance (pre-main-sequence stars are over-estimated). RUWE >= 1.4 is marked (!). Passing means consistent with common distance and motion within the stated errors, not bound.

### 1. NM-ORI-1
**Status:** NEAR MISS - not a candidate under the pre-registered rules

- Distance: 358 pc (1/(mean parallax 2.790 +/- 0.049 mas))
- Separations: d_min = 3.31" (1187 AU), d_max = 8.74" (3131 AU); d6/d1 = 2.64, d2/d1 = 1.25; tier P
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.477; R4 = 5.25"
- Kinematics: chi2 = 3.2 for 9 dof (p = 0.958), proper-motion-only chi2 = 2.7 for 6 dof; floor 1.177 mas/yr; mean (plx, pmra, pmdec) = (2.790, 1.184, 0.274)
- Isolation (strict, all 5/6-parameter neighbours): 1 co-moving within 2.5 R4; annulus count 21 -> lambda = 0.163, P_false = P(N>=3) = 0.00064 (P(N>=4) = 2.6e-05)
- Isolation (variant B, quality-matched neighbours only): 1 within 2.5 R4; annulus 21; P_false = 0.00064. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 6 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 1 co-moving neighbour(s) within 2.5 R4
- Roman pixels: pixel coordinates in r0108303005001001002_0002_wfi16_f213 (F213, start 2026-10-08T08:02:27 UTC); 10 detector-exposures of program 1083 contain the centroid

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017364436980916096 | 83.8034050 | -5.3454422 | 2901.5 | 3726.0 | 2.728 +/- 0.154 | 0.512 +/- 0.137 | 1.031 +/- 0.110 | 17.8 | 14.29 | 1.21 | 3.62 (!) | n/a | n/a | not queried |
| B | 3017364441290500608 | 83.8032812 | -5.3441742 | 2926.1 | 3760.3 | 2.822 +/- 0.074 | 1.007 +/- 0.067 | -0.281 +/- 0.054 | 38.1 | 16.37 | 0.77 | 1.07 | n/a | n/a | not queried |
| C | 3017364441282354176 | 83.8025002 | -5.3452580 | 2930.0 | 3716.6 | 2.764 +/- 0.080 | 0.775 +/- 0.073 | -0.399 +/- 0.060 | 34.4 | 16.57 | 0.73 | 0.83 | n/a | n/a | not queried |
| D | 3017364441287008256 | 83.8032277 | -5.3430222 | 2946.9 | 3792.6 | 2.810 +/- 0.165 | 2.439 +/- 0.146 | 0.745 +/- 0.122 | 17.0 | 17.53 | 0.68 | 0.75 | n/a | n/a | not queried |

### 2. NM-ORI-2
**Status:** NEAR MISS - not a candidate under the pre-registered rules

- Distance: 381 pc (1/(mean parallax 2.627 +/- 0.024 mas))
- Separations: d_min = 4.53" (1724 AU), d_max = 10.20" (3884 AU); d6/d1 = 2.25, d2/d1 = 1.38; tier P
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.489; R4 = 6.31"
- Kinematics: chi2 = 2.2 for 9 dof (p = 0.989), proper-motion-only chi2 = 1.4 for 6 dof; floor 1.109 mas/yr; mean (plx, pmra, pmdec) = (2.627, 1.513, 0.683)
- Isolation (strict, all 5/6-parameter neighbours): 2 co-moving within 2.5 R4; annulus count 21 -> lambda = 0.163, P_false = P(N>=3) = 0.00064 (P(N>=4) = 2.6e-05)
- Isolation (variant B, quality-matched neighbours only): 2 within 2.5 R4; annulus 20; P_false = 0.00056. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 1 (of 11 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 2 co-moving neighbour(s) within 2.5 R4
- Roman pixels: pixel coordinates in r0108303005001001002_0002_wfi16_f213 (F213, start 2026-10-08T08:02:27 UTC); 20 detector-exposures of program 1083 contain the centroid

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017364132050194688 | 83.8159452 | -5.3873141 | 1842.5 | 2725.0 | 2.643 +/- 0.072 | 1.355 +/- 0.058 | 0.250 +/- 0.048 | 36.8 | 6.63 | 0.15 | 1.48 (!) | >2.8 (B9V or earlier) | n/a | not queried |
| B | 3017364132049943680 | 83.8172307 | -5.3852122 | 1841.6 | 2806.4 | 2.655 +/- 0.042 | 1.280 +/- 0.035 | 1.278 +/- 0.028 | 62.7 | 7.83 | 0.53 | 1.46 (!) | >2.8 (B9V or earlier) | n/a | not queried |
| C | 3017364127743288704 | 83.8157234 | -5.3860751 | 1869.7 | 2757.2 | 2.611 +/- 0.031 | 1.345 +/- 0.022 | 1.186 +/- 0.021 | 83.2 | 9.69 | 1.37 | 1.50 (!) | >2.8 (B9V or earlier) | n/a | not queried |
| D | 3017364063323188864 | 83.8178756 | -5.3879307 | 1777.3 | 2738.4 | 2.592 +/- 0.154 | 2.087 +/- 0.130 | 0.013 +/- 0.107 | 16.8 | 13.79 | 0.68 | 1.71 (!) | n/a | n/a | not queried |

### 3. NM-ORI-3
**Status:** NEAR MISS - not a candidate under the pre-registered rules

- Distance: 399 pc (1/(mean parallax 2.510 +/- 0.019 mas))
- Separations: d_min = 2.85" (1137 AU), d_max = 8.66" (3451 AU); d6/d1 = 3.03, d2/d1 = 1.48; tier S
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.528; R4 = 4.74"
- Kinematics: chi2 = 11.4 for 9 dof (p = 0.246), proper-motion-only chi2 = 8.2 for 6 dof; floor 1.059 mas/yr; mean (plx, pmra, pmdec) = (2.510, 1.601, 0.726)
- Isolation (strict, all 5/6-parameter neighbours): 2 co-moving within 2.5 R4; annulus count 30 -> lambda = 0.230, P_false = P(N>=3) = 0.0017 (P(N>=4) = 9.6e-05)
- Isolation (variant B, quality-matched neighbours only): 2 within 2.5 R4; annulus 26; P_false = 0.0011. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 2 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 2 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.0017 >= 1e-3 (annulus count 30)
- Roman pixels: pixel coordinates in r0108303005001001002_0003_wfi16_f213 (F213, start 2026-10-08T08:07:59 UTC); 15 detector-exposures of program 1083 contain the centroid

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017365880089958912 | 83.8278047 | -5.3426985 | 3770.5 | 2676.2 | 2.625 +/- 0.159 | 0.468 +/- 0.143 | 0.399 +/- 0.115 | 16.5 | 11.70 | 2.12 | 9.04 (!) | >2.8 (B9V or earlier) | n/a | not queried |
| B | 3017365880089961728 | 83.8297484 | -5.3440908 | 3692.4 | 2667.6 | 2.509 +/- 0.019 | 0.126 +/- 0.017 | 1.155 +/- 0.014 | 133.5 | 12.10 | 1.17 | 1.21 | 1.5 (Gaia CMD) | 1.8 | not queried |
| C | 3017365884396344064 | 83.8286934 | -5.3419268 | 3758.1 | 2712.8 | 2.555 +/- 0.256 | 3.563 +/- 0.301 | -0.227 +/- 0.272 | 10.0 | 18.06 | 2.22 | 0.97 | n/a | n/a | not queried |
| D | 3017365884396344320 | 83.8297548 | -5.3432981 | 3705.3 | 2690.7 | 1.965 +/- 0.349 | 2.522 +/- 0.343 | 1.427 +/- 0.349 | 5.6 | 18.51 | 0.45 | 0.77 | n/a | n/a | not queried |

### 4. NM-ORI-4
**Status:** NEAR MISS - not a candidate under the pre-registered rules

- Distance: 403 pc (1/(mean parallax 2.482 +/- 0.053 mas))
- Separations: d_min = 2.98" (1201 AU), d_max = 10.98" (4424 AU); d6/d1 = 3.68, d2/d1 = 1.81; tier S
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.328; R4 = 7.32"
- Kinematics: chi2 = 5.0 for 9 dof (p = 0.831), proper-motion-only chi2 = 0.5 for 6 dof; floor 1.047 mas/yr; mean (plx, pmra, pmdec) = (2.482, 1.424, 0.347)
- Isolation (strict, all 5/6-parameter neighbours): 2 co-moving within 2.5 R4; annulus count 110 -> lambda = 0.822, P_false = P(N>=3) = 0.051 (P(N>=4) = 0.01)
- Isolation (variant B, quality-matched neighbours only): 2 within 2.5 R4; annulus 109; P_false = 0.05. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 2 (of 9 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 2 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.051 >= 1e-3 (annulus count 110)
- Roman pixels: pixel coordinates in r0108303005001001002_0002_wfi16_f213 (F213, start 2026-10-08T08:02:27 UTC); 10 detector-exposures of program 1083 contain the centroid

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017361001006985216 | 83.8269660 | -5.4019412 | 1282.9 | 2481.3 | 2.438 +/- 0.068 | 1.280 +/- 0.067 | 0.745 +/- 0.056 | 36.0 | 15.33 | 0.81 | 0.69 | n/a | n/a | not queried |
| B | 3017361005306507264 | 83.8253035 | -5.4003109 | 1357.6 | 2501.4 | 2.449 +/- 0.106 | 1.217 +/- 0.100 | 0.523 +/- 0.094 | 23.1 | 15.97 | 0.71 | 0.60 | n/a | n/a | not queried |
| C | 3017361005314013056 | 83.8263891 | -5.4013450 | 1309.3 | 2489.1 | 2.826 +/- 0.176 | 1.782 +/- 0.374 | 0.125 +/- 0.298 | 16.1 | 16.30 | 0.73 | 0.72 | n/a | n/a | not queried |
| D | 3017361108385556352 | 83.8278305 | -5.3990154 | 1307.8 | 2579.6 | 2.618 +/- 0.321 | 1.737 +/- 0.324 | 0.039 +/- 0.369 | 8.2 | 17.18 | 0.80 | 0.56 | n/a | n/a | not queried |

### 5. NM-ORI-5
**Status:** NEAR MISS - not a candidate under the pre-registered rules

- Distance: 427 pc (1/(mean parallax 2.342 +/- 0.035 mas))
- Separations: d_min = 3.83" (1638 AU), d_max = 12.69" (5419 AU); d6/d1 = 3.31, d2/d1 = 1.75; tier S
- Shape: triangle + 1 interior star; Procrustes RMS to the centred equilateral triangle = 0.318; R4 = 8.24"
- Kinematics: chi2 = 17.1 for 9 dof (p = 0.0477), proper-motion-only chi2 = 1.4 for 6 dof; floor 0.988 mas/yr; mean (plx, pmra, pmdec) = (2.342, 1.561, 0.120)
- Isolation (strict, all 5/6-parameter neighbours): 3 co-moving within 2.5 R4; annulus count 76 -> lambda = 0.570, P_false = P(N>=3) = 0.02 (P(N>=4) = 0.0028)
- Isolation (variant B, quality-matched neighbours only): 3 within 2.5 R4; annulus 76; P_false = 0.02. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 1 (of 10 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 3 co-moving neighbour(s) within 2.5 R4; F1: P_false = 0.02 >= 1e-3 (annulus count 76)
- Roman pixels: pixel coordinates in r0108303005001001002_0002_wfi16_f213 (F213, start 2026-10-08T08:02:27 UTC); 15 detector-exposures of program 1083 contain the centroid

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017364127743283584 | 83.8121568 | -5.3775582 | 2114.1 | 2944.7 | 2.335 +/- 0.053 | 1.925 +/- 0.039 | -0.392 +/- 0.033 | 43.7 | 13.08 | 1.24 | 1.45 (!) | 1.2 (Gaia CMD) | 1.3 | not queried |
| B | 3017364132048871168 | 83.8110700 | -5.3760408 | 2170.5 | 2970.8 | 2.282 +/- 0.059 | 1.084 +/- 0.045 | -0.218 +/- 0.037 | 38.7 | 13.56 | 1.19 | 0.80 | 1.0 (Gaia CMD) | 0.9 | not queried |
| C | 3017364132041551744 | 83.8086973 | -5.3768089 | 2224.8 | 2910.4 | 2.287 +/- 0.094 | 1.397 +/- 0.083 | 0.490 +/- 0.062 | 24.4 | 14.62 | 0.91 | 0.88 | n/a | n/a | not queried |
| D | 3017364132052221824 | 83.8119534 | -5.3754398 | 2155.6 | 3002.4 | 2.904 +/- 0.147 | 2.045 +/- 0.127 | 0.663 +/- 0.092 | 19.7 | 16.27 | 0.81 | 1.03 | n/a | n/a | not queried |
