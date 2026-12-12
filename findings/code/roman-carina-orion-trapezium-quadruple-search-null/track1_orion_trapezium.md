# Track 1: theta1 Orionis (the Orion Trapezium) in calibrated Roman images of program 1083

Coordinates are Gaia DR3 ICRS at epoch 2016.0. Pixel coordinates are 0-based detector pixels (x = column, y = row) in the calibrated Roman image `r0108303005001001002_0002_wfi16_f213` (F213, start 2026-10-08T08:02:27 UTC), from that image's own gwcs at the Gaia position moved to the exposure epoch; the pipeline's Gaia alignment of this exposure reports {"mae": 0.27998813292679364, "nmatches": 318.0, "rmse": 0.3511554747390857, "status": "SUCCESS"} (units as stored in meta.wcs_fit_results, not re-derived here); an independent check here with 39 unsaturated Gaia stars within 110" gives median offsets (-0.19, -0.81) px and a robust scatter of 0.12 px per axis (centroid minus gwcs prediction). The quoted x_px, y_px are the UNCORRECTED gwcs predictions: measured star positions in this exposure lie at the quoted values plus that median offset (about 0.8 px = 90 mas, mostly in y), and after adding it the coordinates are good to about 0.22 px = 25 mas (rms about the median) for unsaturated stars. The same test on two Carina exposures of program 1059 gives median offsets below 0.04 px (work/trapezium/l2_wcs_check.json), so the offset belongs to this exposure's pipeline WCS and not to the method. The five Trapezium stars themselves are saturated and cannot be centroided. Distance = 1/(mean parallax). Masses are approximate main-sequence values from Gaia photometry (code/trapezium/photom.py) and are unreliable here: every star is a known multiple in the WDS and the photometry is of the blend. RUWE >= 1.4 is marked (!). Passing means consistent with common distance and motion within the stated errors, not bound.

### 1. theta1 Ori (WDS 05353-0523) {A,B,C,D}
**Status:** the classical Trapezium; informational test (the system has 42 catalogued components in the WDS, so it is not a catalogued quadruple). Verdict: fails

- Distance: 407 pc (1/(mean parallax 2.459 +/- 0.025 mas))
- Separations: d_min = 8.86" (3603 AU), d_max = 21.51" (8748 AU); d6/d1 = 2.43, d2/d1 = 1.45; tier P
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.553; R4 = 12.58"
- Kinematics: chi2 = 55.4 for 9 dof (p = 1.01e-08), proper-motion-only chi2 = 1.2 for 6 dof; floor 1.037 mas/yr; mean (plx, pmra, pmdec) = (2.459, 1.659, 0.709)
- Isolation (strict, all 5/6-parameter neighbours): 0 co-moving within 2.5 R4; annulus count 1 -> lambda = 0.015, P_false = P(N>=3) = 5.4e-07 (P(N>=4) = 2e-09)
- Isolation (variant B, quality-matched neighbours only): 0 within 2.5 R4; annulus 1; P_false = 5.4e-07. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 48 Gaia sources of any kind)
- **Fails:** K1: chi2 = 55.4 (9 dof, p = 1.0e-08)
- Novelty audit: not applicable (catalogued system: WDS 05353-0523, Salukvadze 05304S0527). El-Badry+ 2021 and SIMBAD-hierarchy checks: see REPORT.md
- Roman pixels: A: 3x3 core flagged SATURATED in 10 of 10 exposures checked; B: 3x3 core flagged SATURATED in 10 of 10 exposures checked; C: 3x3 core flagged SATURATED in 10 of 10 exposures checked; D: 3x3 core flagged SATURATED in 10 of 10 exposures checked; E: 3x3 core flagged SATURATED in 10 of 10 exposures checked

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017364132050194688 | 83.8159452 | -5.3873141 | 1842.5 | 2725.0 | 2.643 +/- 0.072 | 1.355 +/- 0.058 | 0.250 +/- 0.048 | 36.8 | 6.63 | 0.15 | 1.48 (!) | >2.8 (B9V or earlier) | n/a | * tet01 Ori A, sp. type B0V [Ae*] |
| B | 3017364132049943680 | 83.8172307 | -5.3852122 | 1841.6 | 2806.4 | 2.655 +/- 0.042 | 1.280 +/- 0.035 | 1.278 +/- 0.028 | 62.7 | 7.83 | 0.53 | 1.46 (!) | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |
| C | 3017364063330718080 | 83.8186197 | -5.3896961 | 1726.5 | 2699.6 | 2.501 +/- 0.135 | 2.262 +/- 0.101 | 0.994 +/- 0.082 | 18.5 | 4.96 | 0.17 | 1.36 | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |
| D | 3017364063330465152 | 83.8219142 | -5.3879346 | 1662.9 | 2803.6 | 2.282 +/- 0.035 | 1.822 +/- 0.028 | 0.393 +/- 0.024 | 65.9 | 6.58 | 0.26 | 1.14 | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |

### 2. theta1 Ori (WDS 05353-0523) {A,B,C,E}
**Status:** the only one of the 4-subsets of the top-level components that passes every Step-2 test; informational, same caveat. Verdict: passes every test

- Distance: 381 pc (1/(mean parallax 2.625 +/- 0.023 mas))
- Separations: d_min = 4.53" (1726 AU), d_max = 16.89" (6436 AU); d6/d1 = 3.73, d2/d1 = 1.38; tier S
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.513; R4 = 11.31"
- Kinematics: chi2 = 2.7 for 9 dof (p = 0.975), proper-motion-only chi2 = 1.1 for 6 dof; floor 1.107 mas/yr; mean (plx, pmra, pmdec) = (2.625, 1.565, 0.934)
- Isolation (strict, all 5/6-parameter neighbours): 0 co-moving within 2.5 R4; annulus count 0 -> lambda = 0.007, P_false = P(N>=3) = 6.7e-08 (P(N>=4) = 1.2e-10)
- Isolation (variant B, quality-matched neighbours only): 0 within 2.5 R4; annulus 0; P_false = 6.7e-08. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 38 Gaia sources of any kind)
- Novelty audit: not applicable (catalogued system: WDS 05353-0523, Salukvadze 05304S0527). El-Badry+ 2021 and SIMBAD-hierarchy checks: see REPORT.md
- Roman pixels: A: 3x3 core flagged SATURATED in 10 of 10 exposures checked; B: 3x3 core flagged SATURATED in 10 of 10 exposures checked; C: 3x3 core flagged SATURATED in 10 of 10 exposures checked; D: 3x3 core flagged SATURATED in 10 of 10 exposures checked; E: 3x3 core flagged SATURATED in 10 of 10 exposures checked

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 3017364132050194688 | 83.8159452 | -5.3873141 | 1842.5 | 2725.0 | 2.643 +/- 0.072 | 1.355 +/- 0.058 | 0.250 +/- 0.048 | 36.8 | 6.63 | 0.15 | 1.48 (!) | >2.8 (B9V or earlier) | n/a | * tet01 Ori A, sp. type B0V [Ae*] |
| B | 3017364132049943680 | 83.8172307 | -5.3852122 | 1841.6 | 2806.4 | 2.655 +/- 0.042 | 1.280 +/- 0.035 | 1.278 +/- 0.028 | 62.7 | 7.83 | 0.53 | 1.46 (!) | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |
| C | 3017364063330718080 | 83.8186197 | -5.3896961 | 1726.5 | 2699.6 | 2.501 +/- 0.135 | 2.262 +/- 0.101 | 0.994 +/- 0.082 | 18.5 | 4.96 | 0.17 | 1.36 | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |
| E | 3017364127743288704 | 83.8157234 | -5.3860751 | 1869.7 | 2757.2 | 2.611 +/- 0.031 | 1.345 +/- 0.022 | 1.186 +/- 0.021 | 83.2 | 9.69 | 1.37 | 1.50 (!) | >2.8 (B9V or earlier) | n/a | not checked (SIMBAD mirror error), sp. type  [?] |
