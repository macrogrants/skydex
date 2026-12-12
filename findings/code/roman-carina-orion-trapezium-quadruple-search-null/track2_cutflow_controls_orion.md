# Track 2 cut flow, real data versus controls (orion field)

Controls (RULES.md section 6): C1 = astrometric records shuffled among 5/6-parameter stars in 0.25-mag bins over the whole field; C2 = the same inside 5' x 5' cells and 0.5-mag bins; C3 = positions scrambled by 20"-60". N realisations: C1 = 200, C2 = 200, C3 = 200. Entries are mean +/- sd over realisations [min-max]; 'P(>= real)' is the fraction of realisations with at least the real count.

| Cut | Real | C1 | C1 P(>= real) | C2 | C2 P(>= real) | C3 | C3 P(>= real) |
|---|---|---|---|---|---|---|---|
| eligible stars (S2) inside the footprint | 8029 | 7304.40 +/- 32.11 [7230-7404] | 0.00 | 8022.81 +/- 7.62 [8004-8042] | 0.23 | 8009.14 +/- 10.66 [7982-8055] | 0.04 |
| G0: 4-subsets with all separations <= 15" | 163 | 110.64 +/- 20.90 [63-167] | 0.01 | 164.88 +/- 14.48 [124-193] | 0.62 | 127.58 +/- 54.24 [38-376] | 0.17 |
| G1: d1 >= 0.7" | 163 | 110.62 +/- 20.90 [63-167] | 0.01 | 164.68 +/- 14.43 [124-193] | 0.62 | 124.27 +/- 53.84 [38-376] | 0.16 |
| G2: tier P (d6/d1 <= 3) | 69 | 47.27 +/- 9.00 [28-70] | 0.01 | 68.38 +/- 5.31 [50-76] | 0.56 | 44.20 +/- 21.79 [13-171] | 0.10 |
| G2: tier S (3 < d6/d1 <= 4, d2/d1 < 2) | 22 | 16.15 +/- 4.37 [6-26] | 0.12 | 22.61 +/- 2.87 [16-29] | 0.57 | 21.51 +/- 11.66 [5-72] | 0.42 |
| G2: either tier | 91 | 63.41 +/- 11.28 [37-92] | 0.01 | 90.98 +/- 6.70 [72-105] | 0.58 | 65.72 +/- 30.98 [19-238] | 0.15 |
| G3: physical size | 91 | 63.19 +/- 11.22 [37-92] | 0.01 | 90.98 +/- 6.70 [72-105] | 0.58 | 65.72 +/- 30.98 [19-238] | 0.15 |
| K1: chi2 (9 dof) p >= 0.01 | 68 | 0.56 +/- 1.08 [0-9] | 0.00 | 60.48 +/- 8.99 [37-89] | 0.20 | 43.03 +/- 22.42 [12-150] | 0.12 |
| K1R: relaxed-parallax rule | 55 | 0.56 +/- 1.08 [0-9] | 0.00 | 52.30 +/- 10.16 [26-85] | 0.41 | 34.09 +/- 18.53 [8-135] | 0.12 |
| I1: zero co-moving neighbours within 2.5 R4 (strict) | 0 | 0.12 +/- 0.36 [0-2] | 1.00 | 1.12 +/- 0.92 [0-4] | 1.00 | 1.48 +/- 1.28 [0-5] | 1.00 |
| F1: P_false < 1e-3  = FINAL (strict) | 0 | 0.09 +/- 0.30 [0-2] | 1.00 | 0.04 +/- 0.21 [0-1] | 1.00 | 0.37 +/- 0.60 [0-3] | 1.00 |
| FINAL as distinct groups | 0 | 0.08 +/- 0.27 [0-1] | 1.00 | 0.04 +/- 0.21 [0-1] | 1.00 | 0.37 +/- 0.60 [0-3] | 1.00 |
| I1b: isolation, quality-matched neighbours (variant B) | 0 | 0.12 +/- 0.36 [0-2] | 1.00 | 1.20 +/- 0.94 [0-4] | 1.00 | 1.54 +/- 1.29 [0-5] | 1.00 |
| F1b: P_false < 1e-3 (variant B) | 0 | 0.09 +/- 0.30 [0-2] | 1.00 | 0.07 +/- 0.26 [0-1] | 1.00 | 0.40 +/- 0.62 [0-3] | 1.00 |
| variant-B survivors as distinct groups | 0 | 0.08 +/- 0.27 [0-1] | 1.00 | 0.07 +/- 0.26 [0-1] | 1.00 | 0.40 +/- 0.62 [0-3] | 1.00 |

## Injection-recovery (synthetic co-moving quartets at 391 pc, 1 km/s internal dispersion; upper bounds, see 07_injections.py)

Stages: injected = 1000, all_four_eligible_S2 = 969, K1 = 964, I1 = 944, F1_final = 944, I1b = 944, F1b_final = 944

| G of faintest member | N | all four eligible | pass K1 | pass I1 (strict) | FINAL (strict) | FINAL (variant B) |
|---|---|---|---|---|---|---|
| 11-13 | 121 | 0.93 | 0.93 | 0.93 | 0.93 | 0.93 |
| 13-14 | 161 | 0.99 | 0.99 | 0.98 | 0.98 | 0.98 |
| 14-15 | 150 | 0.95 | 0.95 | 0.93 | 0.93 | 0.93 |
| 15-16 | 157 | 0.95 | 0.95 | 0.93 | 0.93 | 0.93 |
| 16-17 | 174 | 0.97 | 0.97 | 0.94 | 0.94 | 0.94 |
| 17-18 | 146 | 1.00 | 0.97 | 0.95 | 0.95 | 0.95 |
| 18-19.1 | 91 | 1.00 | 0.99 | 0.95 | 0.95 | 0.95 |
