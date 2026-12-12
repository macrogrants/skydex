# Track 2, Priority-2 fallback: blind search in planned Roman Galactic Plane Survey deep fields

**Every field here is a planned survey footprint with no Roman image.** The fields are the single-pointing "Deep+Spec" fixed targets of program 1430 (positions from the public APT file); the search region is a disc of 600" about each position (RULES.md amendment 4(b): roll, detector gaps and dithers are not modelled, so a star in the disc is not guaranteed to land on a detector). Quartets containing a relaxed-parallax star are not accepted. Controls: C2 (astrometry shuffled within 5' cells and 0.5-mag bins) and C3 (positions scrambled by 20"-60"), 50/50 realisations per field; the control columns are means per realisation. No injections were run for these fields.

| Field | Gaia sources (cone 840") | S2 in disc | G0 | G1 | G2 | G3 | K1 | K1 (no relaxed star) | I1 | FINAL | C2 K1 | C2 FINAL | C3 K1 | C3 FINAL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Deep+Spec_Acrux | 32318 | 3016 | 256 | 256 | 114 | 103 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_NGC5269+NGC5281 | 27516 | 3554 | 566 | 565 | 313 | 286 | 1 | 1 | 1 | 1 | 0.08 | 0.04 | 0.14 | 0.02 |
| Deep+Spec_Window_319.5_-0.2 | 41647 | 2089 | 79 | 79 | 49 | 47 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_G333 | 42352 | 3665 | 465 | 465 | 251 | 228 | 0 | 0 | 0 | 0 | 0.02 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_ASSC_85 | 27734 | 2330 | 103 | 102 | 59 | 57 | 0 | 0 | 0 | 0 | 0.02 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_Teutsch_84 | 20287 | 2056 | 73 | 73 | 38 | 36 | 1 | 0 | 0 | 0 | 0.00 | 0.00 | 0.20 | 0.00 |
| Deep+Spec_NGC6357_Lobster | 6915 | 926 | 5 | 5 | 3 | 3 | 1 | 0 | 0 | 0 | 0.02 | 0.00 | 0.10 | 0.04 |
| Deep+Spec_Window_355_-0.3 | 69014 | 3486 | 434 | 434 | 262 | 239 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_VVV_CL001_UKS_1 | 42283 | 1913 | 40 | 40 | 19 | 19 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_M17_Omega | 11237 | 1311 | 21 | 21 | 7 | 7 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.02 | 0.00 |
| Deep+Spec_Trumpler_35 | 37460 | 2297 | 86 | 86 | 44 | 35 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.08 | 0.00 |
| Deep+Spec_W40 | 398 | 111 | 15 | 15 | 7 | 7 | 5 | 1 | 0 | 0 | 1.56 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_W44 | 6501 | 1056 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| Deep+Spec_W51 | 17052 | 1177 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| **all 14 fields** | 382714 | 28987 | 2146 | 2144 | 1167 | 1068 | 8 | 2 | 1 | 1 | 1.70 | 0.04 | 0.54 | 0.06 |

Summed over the fields, the number of control quartets that pass every cut, per realisation: C2 mean 0.04, sd 0.20, at least one in 4% of 50 realisations (max 1); C3 mean 0.06, sd 0.24, at least one in 6% of 50 realisations (max 1). Real data: 1.

Coordinates are Gaia DR3 ICRS at epoch 2016.0. There is no Roman image, so no pixel coordinates (x_px, y_px are nan). Distance = 1/(mean parallax). Masses are approximate main-sequence values from Gaia photometry (code/trapezium/photom.py). RUWE >= 1.4 is marked (!). Passing means consistent with common distance and motion within the stated errors, not bound.

## Quartets that pass every criterion (1)

### 1. T2-SURVEY-1
**Status:** passes every Track 2 criterion of amendment 4(b). PLANNED SURVEY FOOTPRINT WITH NO ROMAN IMAGE (field Deep+Spec_NGC5269+NGC5281 of program 1430; centroid 567" from the APT position, search disc 600")

- Distance: 1610 pc (1/(mean parallax 0.621 +/- 0.019 mas))
- Separations: d_min = 5.35" (8605 AU), d_max = 14.00" (22534 AU); d6/d1 = 2.62, d2/d1 = 1.15; tier P
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.588; R4 = 7.10"
- Kinematics: chi2 = 16.0 for 9 dof (p = 0.0679), proper-motion-only chi2 = 10.1 for 6 dof; floor 0.262 mas/yr; mean (plx, pmra, pmdec) = (0.621, -4.690, -2.465)
- Isolation (strict, all 5/6-parameter neighbours): 0 co-moving within 2.5 R4; annulus count 13 -> lambda = 0.104, P_false = P(N>=3) = 0.00017 (P(N>=4) = 4.4e-06)
- Isolation (variant B, quality-matched neighbours only): 0 within 2.5 R4; annulus 11; P_false = 0.00011. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 13 Gaia sources of any kind)
- Novelty audit: WDS rows within 30" of the centroid: 0, within 3" of a member: 0; MSC: 0; Abt & Corbally 2000: 0; Salukvadze (within 3'): 0; El-Badry+ 2021: 0 pair(s) within 30", 0 containing a member (CfA mirror); SIMBAD objects within 30": 3 (types *, LP?); SIMBAD parents of the members: not checked (SIMBAD hierarchy/identifier query not answered); membership/YSO catalogue rows within 3" of a member: HuntReffert2023 3; Skydex: ['skydex commit: 72ee3f23e83c34726729eafd574fe494598f29f9 2026-12-12T00:21:38Z', '1 query position(s), radius 60.0 arcsec: 0 match(es) in 0 Skydex finding(s)']; Hunt & Reffert 2023 cluster assignment per star: A: NGC_5281 (prob. 1.00); B: NGC_5281 (prob. 0.86); C: NGC_5269 (prob. 0.53); D: no row; SIMBAD objects in the 30" cone: Gaia DR3 5864667964577792896 [*] at 3.4"; Gaia DR3 5864667964577793280 [*] at 3.8"; 2MASS J13454760-6255000 [LP?] at 19.2"; SIMBAD object nearest each star, from that cone (Gaia 2016.0 position against SIMBAD position): A: Gaia DR3 5864667964577792896 [*] at 0.09"; B: Gaia DR3 5864667964577793280 [*] at 0.08"; C: no SIMBAD object within 3"; D: no SIMBAD object within 3"; per-star SIMBAD identifier queries: not checked (SIMBAD unreachable)

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5864667964577792896 | 206.4368656 | -62.9136649 | nan | nan | 0.636 +/- 0.028 | -4.766 +/- 0.020 | -2.452 +/- 0.022 | 22.5 | 15.44 | 1.00 | 0.96 | 1.2 (Gaia CMD) | 0.8 | not checked (SIMBAD unreachable) [?] |
| B | 5864667964577793280 | 206.4411862 | -62.9132012 | nan | nan | 0.612 +/- 0.032 | -4.560 +/- 0.022 | -2.437 +/- 0.024 | 19.0 | 15.66 | 1.04 | 0.92 | 1.2 (Gaia CMD) | 0.8 | not checked (SIMBAD unreachable) [?] |
| C | 5864667960245204608 | 206.4421413 | -62.9148478 | nan | nan | 0.545 +/- 0.049 | -4.532 +/- 0.036 | -1.929 +/- 0.036 | 11.1 | 16.52 | 1.15 | 1.00 | 1.0 (Gaia CMD) | 0.7 | not checked (SIMBAD unreachable) [?] |
| D | 5864667960245862912 | 206.4357484 | -62.9122698 | nan | nan | 0.741 +/- 0.074 | -4.900 +/- 0.052 | -3.048 +/- 0.056 | 10.0 | 17.21 | 1.43 | 1.00 | 0.9 (Gaia CMD) | 1.2 | not checked (SIMBAD unreachable) [?] |

## Nearest misses (pass K1 with no relaxed star, fail isolation or the Poisson test): 1

### 1. NM-SURVEY-1
**Status:** NEAR MISS - not a candidate. planned survey footprint with no Roman image (field Deep+Spec_W40)

- Distance: 516 pc (1/(mean parallax 1.940 +/- 0.053 mas))
- Separations: d_min = 3.71" (1911 AU), d_max = 14.22" (7334 AU); d6/d1 = 3.84, d2/d1 = 1.89; tier S
- Shape: convex quadrilateral; Procrustes RMS to the centred equilateral triangle = 0.633; R4 = 8.17"
- Kinematics: chi2 = 14.5 for 9 dof (p = 0.104), proper-motion-only chi2 = 6.0 for 6 dof; floor 0.818 mas/yr; mean (plx, pmra, pmdec) = (1.940, -0.196, -7.040)
- Isolation (strict, all 5/6-parameter neighbours): 1 co-moving within 2.5 R4; annulus count 8 -> lambda = 0.067, P_false = P(N>=3) = 4.7e-05 (P(N>=4) = 7.8e-07)
- Isolation (variant B, quality-matched neighbours only): 1 within 2.5 R4; annulus 8; P_false = 4.7e-05. Gaia sources without 5/6-parameter astrometry in the magnitude window within 2.5 R4: 0 (of 7 Gaia sources of any kind)
- **Fails:** I1 (strict isolation): 1 co-moving neighbour(s) within 2.5 R4

| Star | Gaia DR3 source_id | RA (deg) | Dec (deg) | x_px | y_px | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | plx/err | G | BP-RP | RUWE | ~Mass (Msun) | ~A_V | SIMBAD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 4270235538575261696 | 277.8659548 | -2.0899414 | nan | nan | 2.458 +/- 0.261 | -0.035 +/- 0.285 | -7.830 +/- 0.243 | 9.4 | 12.41 | 3.95 | 6.32 (!) | >2.8 (B9V or earlier) | n/a | not queried |
| B | 4270235847813513344 | 277.8652343 | -2.0860566 | nan | nan | 1.970 +/- 0.078 | 0.353 +/- 0.086 | -6.811 +/- 0.073 | 25.3 | 15.67 | 4.60 | 1.30 | >2.8 (B9V or earlier) | n/a | not queried |
| C | 4270235847813513216 | 277.8666685 | -2.0881331 | nan | nan | 1.938 +/- 0.084 | -1.026 +/- 0.093 | -5.732 +/- 0.080 | 23.1 | 16.17 | 4.61 | 1.19 | >2.8 (B9V or earlier) | n/a | not queried |
| D | 4270235847813513472 | 277.8644174 | -2.0866835 | nan | nan | 1.578 +/- 0.171 | -0.092 +/- 0.184 | -7.863 +/- 0.159 | 9.2 | 17.26 | 5.08 | 1.44 (!) | >2.8 (B9V or earlier) | n/a | not queried |
