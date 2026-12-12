# Track 2 cut flow, real data versus controls (carina field)

Controls (RULES.md section 6): C1 = astrometric records shuffled among 5/6-parameter stars in 0.25-mag bins over the whole field; C2 = the same inside 5' x 5' cells and 0.5-mag bins; C3 = positions scrambled by 20"-60". N realisations: C1 = 200, C2 = 200, C3 = 200. Entries are mean +/- sd over realisations [min-max]; 'P(>= real)' is the fraction of realisations with at least the real count.

| Cut | Real | C1 | C1 P(>= real) | C2 | C2 P(>= real) | C3 | C3 P(>= real) |
|---|---|---|---|---|---|---|---|
| eligible stars (S2) inside the footprint | 37639 | 36707.68 +/- 55.34 [36582-36861] | 0.00 | 37606.38 +/- 26.31 [37547-37675] | 0.12 | 37694.72 +/- 27.64 [37614-37767] | 0.98 |
| G0: 4-subsets with all separations <= 15" | 2636 | 3538.64 +/- 170.01 [3090-4023] | 1.00 | 2988.65 +/- 151.00 [2622-3514] | 0.99 | 2598.96 +/- 161.33 [2190-3173] | 0.40 |
| G1: d1 >= 0.7" | 2622 | 3500.84 +/- 166.74 [3064-3953] | 1.00 | 2953.77 +/- 148.93 [2580-3489] | 0.99 | 2528.45 +/- 157.19 [2147-3114] | 0.27 |
| G2: tier P (d6/d1 <= 3) | 941 | 1193.43 +/- 72.83 [1005-1416] | 1.00 | 983.94 +/- 58.28 [843-1179] | 0.76 | 908.37 +/- 65.77 [739-1109] | 0.29 |
| G2: tier S (3 < d6/d1 <= 4, d2/d1 < 2) | 486 | 594.17 +/- 40.83 [489-711] | 1.00 | 498.88 +/- 34.67 [394-602] | 0.62 | 445.51 +/- 39.40 [353-579] | 0.15 |
| G2: either tier | 1427 | 1787.61 +/- 101.47 [1540-2038] | 1.00 | 1482.82 +/- 82.63 [1237-1779] | 0.71 | 1353.88 +/- 89.91 [1158-1688] | 0.20 |
| G3: physical size | 1255 | 1643.07 +/- 92.26 [1397-1864] | 1.00 | 1322.44 +/- 75.50 [1099-1592] | 0.84 | 1203.18 +/- 81.91 [1005-1522] | 0.25 |
| K1: chi2 (9 dof) p >= 0.01 | 14 | 0.23 +/- 0.56 [0-4] | 0.00 | 14.75 +/- 6.41 [1-35] | 0.51 | 12.85 +/- 9.15 [0-55] | 0.34 |
| K1R: relaxed-parallax rule | 14 | 0.06 +/- 0.24 [0-1] | 0.00 | 13.15 +/- 6.07 [1-34] | 0.39 | 11.20 +/- 8.21 [0-46] | 0.29 |
| I1: zero co-moving neighbours within 2.5 R4 (strict) | 3 | 0.01 +/- 0.12 [0-1] | 0.00 | 1.44 +/- 0.95 [0-4] | 0.15 | 0.78 +/- 0.82 [0-4] | 0.04 |
| F1: P_false < 1e-3  = FINAL (strict) | 0 | 0.01 +/- 0.12 [0-1] | 1.00 | 0.04 +/- 0.21 [0-2] | 1.00 | 0.25 +/- 0.51 [0-3] | 1.00 |
| FINAL as distinct groups | 0 | 0.01 +/- 0.12 [0-1] | 1.00 | 0.03 +/- 0.17 [0-1] | 1.00 | 0.25 +/- 0.51 [0-3] | 1.00 |
| I1b: isolation, quality-matched neighbours (variant B) | 3 | 0.04 +/- 0.20 [0-1] | 0.00 | 1.65 +/- 1.04 [0-4] | 0.21 | 1.06 +/- 0.98 [0-5] | 0.09 |
| F1b: P_false < 1e-3 (variant B) | 0 | 0.04 +/- 0.20 [0-1] | 1.00 | 0.14 +/- 0.38 [0-2] | 1.00 | 0.40 +/- 0.65 [0-3] | 1.00 |
| variant-B survivors as distinct groups | 0 | 0.04 +/- 0.20 [0-1] | 1.00 | 0.14 +/- 0.36 [0-2] | 1.00 | 0.40 +/- 0.65 [0-3] | 1.00 |

## Injection-recovery (synthetic co-moving quartets at 2350 pc, 1 km/s internal dispersion; upper bounds, see 07_injections.py)

Stages: injected = 1000, all_four_eligible_S2 = 795, K1 = 792, I1 = 731, F1_final = 730, I1b = 749, F1b_final = 749

| G of faintest member | N | all four eligible | pass K1 | pass I1 (strict) | FINAL (strict) | FINAL (variant B) |
|---|---|---|---|---|---|---|
| 11-13 | 130 | 0.82 | 0.82 | 0.82 | 0.82 | 0.82 |
| 13-14 | 151 | 0.90 | 0.90 | 0.89 | 0.89 | 0.89 |
| 14-15 | 170 | 0.85 | 0.85 | 0.82 | 0.82 | 0.82 |
| 15-16 | 159 | 0.84 | 0.84 | 0.76 | 0.76 | 0.77 |
| 16-17 | 148 | 0.87 | 0.87 | 0.79 | 0.79 | 0.82 |
| 17-18 | 154 | 0.81 | 0.81 | 0.65 | 0.65 | 0.70 |
| 18-19.1 | 88 | 0.25 | 0.22 | 0.14 | 0.12 | 0.19 |
