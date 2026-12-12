# Trapezium-type quadruples in Roman imagery: final report

Attached copy of the search report. 4 line(s) about session logistics and figure choice were removed. Note on rounding: the Carina recovery in the faintest bin is 11 of 88 = 0.125, written 0.13 below and 0.12 in the tables.



Date of work: 2026-12-11/12 (UTC). Rules file with every amendment: `work/trapezium/RULES.md`.

## 1. Result in brief

- **Real Roman imagery: no candidates.** The blind Gaia DR3 search returns 0 quartets in the Carina release image and 0 in the Orion field of program 1083. The counts at every stage match the scrambled controls. No catalogued quadruple inside any public Roman image passes the same tests.
- **Orion Trapezium.** theta1 Ori is the only catalogued Trapezium inside Roman images (10 calibrated exposures of program 1083). It has 42 catalogued components, so it is not an N = 4 system. Of its four-star subsets, {A,B,C,E} passes every test and the classical {A,B,C,D} fails. All five stars are saturated in every exposure.
- **Fallback to planned survey footprints: one object, T2-SURVEY-1.** It is a quartet of G = 15.4–17.2 stars in the planned Galactic Plane Survey deep field "NGC 5269 + NGC 5281", with no Roman image. Scrambled catalogues of the same 14 fields produce a passing quartet in 4–6% of trials, and three of the four stars are catalogued members of two overlapping open clusters, so it is weak.

## 2. Roman imagery established and its astrometry

**Carina release image (Priority 1).** Release STScI 2026-211a, "Carina Nebula Complex", page `https://science.nasa.gov/asset/roman/carina-nebula-complex/`. I used the full-resolution TIFF from that page (`Full-Res-For-Print.tif`, 45680 x 28406 px, 2.23 GB), which carries an embedded AVM WCS. It is a display-stretched colour composite built from program 1059 (Carina / Gum 31 / NGC 3324 / NGC 3293, observed 2026-10-23).

- **Method.** 226,251 Gaia DR3 sources in the padded footprint were moved to epoch 2026.81, and 68,013 isolated stars of G = 16–20 were centroided. The stretch clips the cores of 91% of Gaia stars, so the fit uses G >= 18 only and the brighter stars are held out as a check.
- **Fit.** The AVM WCS as shipped already has an rms of 0.154 px radial. A TAN solution with a 4th-order polynomial correction (order chosen by cross-validation) was fitted on 40,109 stars.
- **Accuracy.** The rms is 0.080 / 0.079 px per axis, **0.112 px = 12.3 mas radial**.
- **Residual variation.** Medians in 12 x 8 cells are at most 0.113 px (rms 0.046 px), and cell rms ranges 0.090–0.141 px. Held-out G = 16–18 stars have median offsets <= 0.03 px, with about 99% within 1 px.
- **Geometry.** Scale 0.11000"/px; image-up is at position angle 79.72 deg east of north; centre (159.5551, -58.5764); 6.8% of the raster is blank.
- **Pixel coordinates.** Every Carina pixel coordinate in the tables is a release-image pixel (0-based, y from the top) with this 0.11 px rms per star.

**Calibrated (L2) detector images.** These come from the public bucket `stpubdata/roman/public/<program>/L2/`.

- Program 1059 has 2,592 detector-exposures in 8 filters; they were used for the Carina pixel checks.
- Program 1083 visit `r0108303...` is the Orion Nebula region: 2,160 detector-exposures, 2026-10-08, 294 s, F062/F106/F158/F213/F146, RA 82.8–84.9, Dec -6.4 to -4.4.
- There is no release raster for Orion, so the footprint is the union of the detector polygons with a 50 px margin.
- Pixel coordinates in L2 images come from each exposure's own pipeline WCS (gwcs).

I checked that WCS independently with 40 unsaturated Gaia stars per exposure:

| Exposure | Median offset (px) | rms about median (px) |
|---|---|---|
| Carina `r0105901001001007001_0001_wfi05_f213` | (-0.04, +0.01) | 0.08 |
| Carina `r0105901001001001001_0001_wfi05_f062` | (-0.04, +0.01) | 0.07 |
| Orion reference `r0108303005001001002_0002_wfi16_f213` | **(-0.13, -0.74)** | 0.21 |
| Orion `r0108303005001002007_0002_wfi16_f062` | (0.00, -0.08) | 0.18 |

A second sample of 39 stars within 110" of the Trapezium in the Orion reference exposure gives (-0.19, -0.81) px. So the quoted Orion pixel coordinates are uncorrected gwcs predictions. Real star positions in that exposure sit about 0.8 px (90 mas) lower in y, and after that shift they are good to about 0.2 px.

**Other public Roman fields.** Positions of the classical Trapezium catalogues were tested against the detector polygons of every public visit in the project's visit index; 13 catalogue rows fall in a Roman image (section 4). A screenshot PNG of the Carina image that was already in the project has no WCS and was not used.

## 3. Track 2: blind Gaia DR3 search

The cuts are those in the task:

- d1 >= 0.7" and all six separations <= 15";
- d6/d1 <= 3, or <= 4 with d2/d1 < 2;
- parallax/error >= 5;
- joint chi-squared on parallax and proper motion with a 2 km/s floor;
- no co-moving star within 2.5 R4;
- annulus-based Poisson P_false < 1e-3.

P_false is P(N >= 3 | lambda), where lambda is the expected number of co-moving stars inside R4 from the [3 R4, 12 R4] annulus count plus one.

**Cut flow, real data.**

| Stage | Carina image | Orion (prog. 1083) |
|---|---|---|
| Gaia sources downloaded | 226,251 | 46,921 |
| Eligible stars inside the footprint | 37,639 | 8,029 |
| G0: 4-subsets with all separations <= 15" | 2,636 | 163 |
| G2: non-hierarchical (either tier) | 1,427 | 91 |
| G3: size | 1,255 | 91 |
| K1: common parallax and proper motion | 14 | 68 |
| K1R: relaxed-parallax rule | 14 | 55 |
| I1: isolated | 3 | 0 |
| F1: P_false < 1e-3 = **final** | **0** | **0** |

**Controls (200 realisations each; mean +/- sd per realisation).** C1 = astrometry shuffled over the whole field, C2 = shuffled within 5' cells, C3 = positions scrambled by 20"–60".

| | Real | C1 | C2 | C3 |
|---|---|---|---|---|
| Carina K1 | 14 | 0.23 +/- 0.56 | 14.75 +/- 6.41 | 12.85 +/- 9.15 |
| Carina I1 | 3 | 0.01 | 1.44 +/- 0.95 | 0.78 +/- 0.82 |
| Carina final | 0 | 0.01 +/- 0.12 | 0.04 +/- 0.21 | 0.25 +/- 0.51 |
| Orion K1R | 55 | 0.56 +/- 1.08 | 52.3 +/- 10.2 | 34.1 +/- 18.5 |
| Orion I1 | 0 | 0.12 | 1.12 +/- 0.92 | 1.48 +/- 1.28 |
| Orion final | 0 | 0.09 | 0.04 | 0.37 +/- 0.60 |

The real counts are within the scatter of the local controls (C2, C3) at every stage. The co-moving quartets that exist are what cluster members in NGC 3293 / Gum 31 and the Orion Nebula Cluster produce by chance. There is no excess to attribute to physical quadruples.

**Injection-recovery (1,000 synthetic quartets per field; upper bounds).**

- Carina at 2,350 pc: 73% recovered overall. By G of the faintest member: 0.82 (11–13), 0.89 (13–14), 0.82 (14–15), 0.76 (15–16), 0.79 (16–17), 0.65 (17–18), 0.13 (18–19.1).
- Orion at 391 pc: 94% overall (0.93–0.98 per bin).
- So the null result is not a sensitivity failure down to G of about 17.5 in Carina. These numbers do not include Gaia's own incompleteness for close pairs or in nebulosity.

**Gaia limits at 2.35 kpc.** A 0.03 mas parallax error is about 170 pc in depth, and the 15" limit is 35,000 AU. The tests can show consistency with a common distance and motion. They cannot show that four stars are within 0.2 pc of each other along the line of sight, or bound.

**Ranked table: none in either field.** Nearest misses (not candidates):

| Name | Gaia DR3 source_ids | Centroid (deg) | G | Separations | d6/d1 | chi2 (9 dof) | N_iso | P_false | Fails |
|---|---|---|---|---|---|---|---|---|---|
| NM-1 | 5351446963566469504, 5351446963566466560, 5351446963571503488, 5351446963566470656 | 158.98857, -58.25068 | 12.8–14.9 | 4.41"–11.07" | 2.51 | 13.0 | 0 | 0.0024 | F1 |
| NM-2 | 5351447204084953088, 5351447204067256576, 5351447204067269888, 5351447204084603008 | 158.93885, -58.24163 | 11.2–14.0 | 4.23"–9.22" | 2.18 | 6.5 | 0 | 0.0028 | F1 |
| NM-3 | 5351448544114492672, 5351448539797519104, 5351448544114490368, 5351448544114494592 | 158.97727, -58.21665 | 9.1–14.4 | 6.67"–14.95" | 2.24 | 3.4 | 1 | 0.013 | I1, F1 |
| NM-ORI-1 | 3017364436980916096, 3017364441290500608, 3017364441282354176, 3017364441287008256 | 83.80310, -5.34447 | 14.3–17.5 | 3.31"–8.74" | 2.64 | 3.2 | 1 | 0.00064 | I1 |
| NM-ORI-2 | 3017364132050194688, 3017364132049943680, 3017364127743288704, 3017364063323188864 | 83.81669, -5.38663 | 6.6–13.8 | 4.53"–10.20" | 2.25 | 2.2 | 2 | 0.00064 | I1 |

- NM-1 and NM-2 are four NGC 3293 members each (SIMBAD lists all eight stars as children of NGC 3293).
- NM-ORI-2 is theta1 Ori A, B, E plus a fourth star.
- NM-4 to NM-6 and NM-ORI-3 to NM-ORI-5 are in the tables.

**Pixel checks.** Every star of NM-1, NM-2 and both Carina Track 1 systems has its core flagged SATURATED in all 8 filters of the L2 images, and is display-clipped in the release raster. Centroids of these stars in Roman data are not meaningful.

## 4. Track 1: catalogued systems

**What each catalogue ID is, as checked.**

| Requested | What it resolved to | Inside the Carina image |
|---|---|---|
| WDS `B/wds/wds` | WDS; 45 systems in a 52' cone | 28 systems: 25 doubles, 1 triple, 1 quadruple, 1 six-component |
| MSC `J/ApJS/235/6` | Tokovinin MSC | 1 system (WDS 10374-5837, 3 components, hierarchical) |
| Salukvadze `V/44` | Does not resolve on any reachable host; `I/134` (Salukvadze 1978, 412 systems, no coordinates) used instead | None within 3' (nearest 68.6') |
| Abt & Corbally `J/ApJ/541/841` | 310 rows, none south of Dec -29 deg | None |
| SIMBAD | CfA mirror | 10 objects of type `**`, each with at most 2 listed children |

Salukvadze positions were derived from the IDS designations (B1900, 1' precision) and precessed. As a control, the method places entry 05304S0527 0.67' from theta1 Ori C.

**Carina image: no confirmed catalogued quadruple.**

| System | Components and Gaia DR3 match | Verdict | Failing criteria |
|---|---|---|---|
| WDS 10358-5814 (the one catalogued quadruple; in NGC 3293) | A 5351447238444357760, B 5351447234127452672, C 5351447238427079936, D 5351447238427051136; match separations 0.03"–0.08" | Fails | d6/d1 = 6.36 (hierarchical); d6 = 15.39" > 15"; 1 co-moving neighbour; P_false = 0.011. Astrometry is consistent (chi2 18.0 / 9 dof) |
| WDS 10374-5837 = HD 92206 (6 components; top-level A,B,C,D tested for information) | 5350671494307479808, 5350671498620168448, 5350671498628525824, 5350671494313891584 | Fails | d6/d1 = 3.45 with d2/d1 = 2.46; d6 = 18.43"; 2 co-moving neighbours |

**Other public Roman fields (still real imagery).** Thirteen classical-catalogue rows fall in a Roman detector image. The systems behind them:

| Catalogue entry | WDS | Roman program(s) | Outcome |
|---|---|---|---|
| Salukvadze 05304S0527 | 05353-0523 = theta1 Ori | 1083 (also 1028) | See below |
| Salukvadze 05189S6920 | 05182-6914 (LMC; B,C,Aa,Ab) | 1006 and six others | Not testable: Ab has no Gaia source within 1.5" |
| Salukvadze 19396N4029 | 19429+4043 (quadruple) | 1087 | Fails: d6/d1 = 84.6, chi2 = 9074 |
| Salukvadze 19204N3930 = Trap 700 | 19238+3942 (15 components) | 1087 | No subset passes |
| Trap 344 = HD 81162 | 09247+2641 (quadruple) | 1020 | Not testable: two components share one Gaia source |
| Trap 654 | 18480+4352 (8 components) | 1087 | No subset passes |
| Trap 696 | 19208+3739 (11 components) | 1087 | No subset passes |
| Trap 714 = HD 185116 | 19355+4626 (quadruple) | 1007, 1043, 1087 | Not testable: B and C have no Gaia source within 1.5" |

**theta1 Ori.** The WDS lists 42 components (26 top-level); 16 top-level components have their own Gaia source.

- **Subsets.** Of 1,820 four-subsets, 715 have four full astrometric solutions, 299 pass the geometry cuts, 89 also pass the kinematic cut, and **1 passes everything: {A,B,C,E}**. One pass among 715 testable subsets is not strong evidence for that particular subset.
- **{A,B,C,E}.** Separations 4.53"–16.89" (1,726–6,436 AU at 381 pc), d6/d1 = 3.73 with d2/d1 = 1.38 (secondary tier), chi2 = 2.7 / 9 dof, no co-moving neighbour, P_false = 6.7e-8.
- **Classical {A,B,C,D}.** Separations 8.86"–21.51", d6/d1 = 2.43, but chi2 = 55.4 (p = 1e-8). It fails only because the DR3 parallax of D (2.282 +/- 0.035 mas) differs from A, B, C, E (2.50–2.66 mas). The same discrepancy is why D does not count as a co-moving neighbour of {A,B,C,E}.
- **Caveats.** RUWE is 1.48, 1.46, 1.50 for A, B, E (>= 1.4). Each "star" is itself a catalogued multiple. Gaia has no radial velocity for any of them.

| Star | Gaia DR3 source_id | plx (mas) | pmra, pmdec (mas/yr) | G | RUWE | x, y px in `r0108303005001001002_0002_wfi16_f213` |
|---|---|---|---|---|---|---|
| A | 3017364132050194688 | 2.643 +/- 0.072 | 1.355, 0.250 | 6.63 | 1.48 | 1842.5, 2725.0 |
| B | 3017364132049943680 | 2.655 +/- 0.042 | 1.280, 1.278 | 7.83 | 1.46 | 1841.6, 2806.4 |
| C | 3017364063330718080 | 2.501 +/- 0.135 | 2.262, 0.994 | 4.96 | 1.36 | 1726.5, 2699.6 |
| D | 3017364063330465152 | 2.282 +/- 0.035 | 1.822, 0.393 | 6.58 | 1.14 | 1662.9, 2803.6 |
| E | 3017364127743288704 | 2.611 +/- 0.031 | 1.345, 1.186 | 9.69 | 1.50 | 1869.7, 2757.2 |

Pixel coordinates are uncorrected gwcs predictions. Add about (-0.15, -0.8) px for the measured frame, after which they are good to about 0.2 px (section 2). All five cores are flagged SATURATED in 10 of 10 exposures.

**Ranked Track 1 table: none.** No catalogued quadruple is confirmed.

## 5. Priority-2 fallback: planned survey footprints with no Roman image

This was triggered by the task's own rule, since Priority 1 gave no strong candidate in either track. Footprints were parsed from the public APT files of programs 1430 (Galactic Plane Survey), 1400 (High-Latitude Wide-Area Survey) and 1420 (Galactic Bulge Time-Domain Survey). Roll angles, detector gaps and the as-flown schedule are not modelled.

**Track 1.** 58 classical-catalogue entries lie inside (53) or at the edge (5) of a planned region: 38 in the Galactic Plane Survey and 20 in the High-Latitude survey. **None passes.**

- 14 are catalogued quadruples in the WDS. None passes: most fail the kinematic test with chi2 in the hundreds or thousands, and 5 are not testable.
- 20 have only 3 WDS components, and 2 have no WDS entry within 180".
- No four-subset of the larger systems passes.

**Track 2.** I ran the blind search in 14 single-pointing "Deep+Spec" fields of program 1430, each a 600" disc about the APT position (382,714 Gaia sources in all).

- Cut flow summed over the fields: 2,146 four-subsets, 1,068 after geometry and size, 8 pass the kinematic cut, 2 of those contain no relaxed-parallax star, and **1 passes everything**.
- Controls (50 realisations per field): 0.04 (C2) and 0.06 (C3) passing quartets per realisation summed over the 14 fields, with at least one in 4% and 6% of realisations.

**T2-SURVEY-1 (planned survey footprint with no Roman image).** Field "Deep+Spec NGC5269+NGC5281"; centroid (206.43899, -62.91350), 567" from the planned pointing. The nearest public Roman pointing is 13 deg away.

| Star | Gaia DR3 source_id | RA, Dec (deg, 2016.0) | plx (mas) | pmra (mas/yr) | pmdec (mas/yr) | G | BP-RP | RUWE | ~Mass (Msun) |
|---|---|---|---|---|---|---|---|---|---|
| A | 5864667964577792896 | 206.4368656, -62.9136649 | 0.636 +/- 0.028 | -4.766 +/- 0.020 | -2.452 +/- 0.022 | 15.44 | 1.00 | 0.96 | 1.2 |
| B | 5864667964577793280 | 206.4411862, -62.9132012 | 0.612 +/- 0.032 | -4.560 +/- 0.022 | -2.437 +/- 0.024 | 15.66 | 1.04 | 0.92 | 1.2 |
| C | 5864667960245204608 | 206.4421413, -62.9148478 | 0.545 +/- 0.049 | -4.532 +/- 0.036 | -1.929 +/- 0.036 | 16.52 | 1.15 | 1.00 | 1.0 |
| D | 5864667960245862912 | 206.4357484, -62.9122698 | 0.741 +/- 0.074 | -4.900 +/- 0.052 | -3.048 +/- 0.056 | 17.21 | 1.43 | 1.00 | 0.9 |

- **Geometry.** Distance 1,610 pc (1 / mean parallax 0.621 +/- 0.019 mas). Separations 5.35"–14.00" (8,605–22,534 AU); d6/d1 = 2.62; convex quadrilateral; Procrustes RMS 0.588.
- **Kinematics.** chi2 = 16.0 / 9 dof (p = 0.068). No co-moving neighbour within 2.5 R4; annulus count 13; P_false = 1.7e-4. No Gaia radial velocities.
- **Masses.** Main-sequence estimates from the Gaia colour-magnitude position with A_V of about 0.7–1.2 fitted per star; approximate only.
- **Why it is weak.**
  - Its proper motion sits in the densest part of the local field distribution.
  - Hunt & Reffert 2023 assign A and B to NGC 5281 (probabilities 1.00, 0.86), C to NGC 5269 (0.53), and have no row for D.
  - The per-field chance of a passing control quartet is 2–4%.
  - Summed over everything searched in this project (Carina, Orion, 14 fallback fields), the controls expect 0.12 (C2) to 0.68 (C3) false survivors. One survivor is what chance would give.
- **Status.** It is consistent with common distance and motion within the stated errors; nothing shows it is bound.

One near miss in these fields (NM-SURVEY-1, W40 field) fails isolation.

## 6. Novelty audit

Cones of 30" about the centroid and 3" about each star were queried; responses are saved under `queries/audit/` and `queries/elbadry/`.

| Target | WDS | MSC | Abt & Corbally | Salukvadze | El-Badry 2021 | SIMBAD | Membership |
|---|---|---|---|---|---|---|---|
| NM-1 | 0 rows | 0 | 0 | 0 (nearest 95') | 0 pairs | 33 objects in 30"; all four stars are children of NGC 3293 | Hunt & Reffert rows for 3 stars |
| NM-2 | 3 rows in 30", none within 3" of a member | 0 | 0 | 0 | 0 pairs | Members are V* V438 Car and three Cl* NGC 3293 stars | Cluster members |
| T2-SURVEY-1 | 0 rows | 0 | 0 | 0 (nearest 239') | 0 pairs | 3 objects in 30": A and B as plain Gaia-named stars, plus a 2MASS source 19" away; C and D have no SIMBAD object | A, B in NGC 5281; C in NGC 5269 |

- T2-SURVEY-1 is not listed as a multiple system in any catalogue checked. Its stars are catalogued only as cluster members. The project's Skydex index has no match within 60" (existing index; not rebuilt).
- El-Badry 2021 (`J/MNRAS/506/2269`) resolves only on the CfA VizieR mirror, where a control cone returned 1 row. I did not verify that catalogue's distance coverage, so zero rows at 1.6–2.35 kpc may be uninformative.
- The Carina YSO/OB membership catalogues returned 0 rows for the survey candidate; they are Carina-specific, so that says nothing about it.

## 7. Not checked, or failed

- **CDS Strasbourg (VizieR, SIMBAD) was unavailable throughout.** VizieR queries went to the IDIA mirror and SIMBAD to the CfA mirror, which timed out (HTTP 504) intermittently. As a result:
  - SIMBAD identifiers of theta1 Ori B–E were not retrieved (A is `* tet01 Ori A`, B0V).
  - The SIMBAD hierarchy for the Orion stars was not retrieved.
  - The per-star SIMBAD identifier queries for T2-SURVEY-1 were not answered; its per-star result comes from the one successful 30" cone.
- **Salukvadze.** `V/44` was not found on any reachable host, so Salukvadze is represented only by the 1978 list `I/134`.
- **Abt & Corbally 2000.** It has no rows south of Dec -29 deg, so it cannot say anything about Carina.
- **astroquery.** Not installed or used; all queries are plain HTTP (TAP and VizieR ASU).
- **Track 2 was not run on other public Roman fields** (for example programs 1053 and 1054 in the Galactic plane and bulge). Only Carina and Orion were blind-searched; other programs were checked for Track 1 positions only.
- **Fallback coverage.**
  - Not blind-searched: the wide-area regions of programs 1430 and 1400, the time-domain mosaics of 1430, the bulge fields of 1420, and program 1410.
  - Track 1 there covers only the two classical Trapezium catalogues, not every WDS or MSC quadruple.
  - No injections were run for the fallback fields.
- **Orion search size.** The Orion blind search is limited to d6 <= 15" (about 6,000 AU), not the 30,000 AU the task allows for nearer regions. Wider quartets there were not searched.
- **Radial velocities and masses.** No radial velocities exist for any listed star. 2MASS photometry was downloaded but masses use Gaia photometry only. Masses for the Orion stars are unreliable (blended multiples).
- **Plates not individually viewed.** The Orion F062 and F158 plates and the NM-2 and Carina Track 1 diagnostic panels were rendered by the same code as the ones I checked. Viewed and checked: both Carina Track 1 plates, NM-1, NM-2, the Orion F213 and F106 plates, the Orion and NM-1 diagnostics, and the T2-SURVEY-1 chart and diagnostics.
- **Pipeline WCS-fit numbers.** The pipeline's own figures for the Orion exposure (rmse 0.351, 318 matches) are quoted as stored; their units were not re-derived.
- **`run_all.sh`.** It passes a syntax check but was not executed end to end; each step was run individually.

## 8. Rule changes

All are recorded with timestamps in `RULES.md` (pre-registered 2026-12-11 22:30Z).

| Change | When relative to results |
|---|---|
| Dry run of the search on partial Gaia data (22:52Z) | Recorded before the full run |
| Amendment 1: controls raised from 20 to 200 realisations | After seeing the real Carina cut flow; no cut changed |
| Amendment 2: Orion field of program 1083 added; separations kept at <= 15"; relaxed-parallax rule not used there | After the Carina result and after the Track 1 test of theta1 Ori, before the Orion blind search |
| Amendment 3: a Gaia source belongs to only one catalogued component; subsets of large systems summarised by counts | After the first run, which listed a duplicate "pass" |
| Amendment 4(a): fallback Track 1 on planned survey regions; subset enumeration capped at 18 components | After seeing about ten log lines, all failures |
| Amendment 4(b): fallback Track 2 on 14 deep fields; no relaxed-parallax stars; controls C2 and C3 only, 50 per field | Before any Gaia data of those fields were downloaded |
| WCS centroiding changed (clipped star cores) | Astrometry only, not a search cut |
| One fallback field re-downloaded after truncation at 50,000 rows | Before any survivor was examined |
| Salukvadze `V/44` replaced by `I/134` | Forced by availability |

Two bugs were found and fixed before any affected number was used:

- An epoch was passed where an epoch difference was expected. This moved the Orion plate circles by about 4" and was found by viewing the plate.
- Gaia source ids lost precision in CSV output. They are now written as strings.

## 9. Deliverables

Everything is in `work/trapezium/deliverables/`.

| File | Content |
|---|---|
| `captions.md` | Captions and the release-page credit line |
| `QUERY_LOG.md` | Every query (829 records): UTC time, service, exact query or URL, row count |
| `roman_release_wcs.json`, `roman_release_wcs_fits_header.txt`, `wcs_residuals.png` | Solved WCS of the Carina release image and its residuals |
| `track2_ranked.md/.csv`, `track2_ranked_orion.md/.csv` | Track 2 ranked tables (both empty) |
| `track2_near_misses.md/.csv`, `track2_near_misses_orion.md/.csv` | Nearest misses with every per-star value |
| `track2_cutflow_controls.md/.csv`, `track2_cutflow_controls_orion.md/.csv` | Cut flow, controls, injections |
| `track2_survey_footprints.md/.csv`, `track2_survey_footprints_cutflow_controls.csv` | Fallback Track 2, including T2-SURVEY-1 |
| `track1_ranked.md/.csv` | Track 1 ranked table (empty) |
| `track1_tested_systems.md/.csv`, `track1_catalogued_systems.csv`, `track1_component_matches.csv` | Carina catalogued systems, matches and tests |
| `track1_orion_trapezium.md/.csv`, `track1_orion_pixel_checks.csv` | theta1 Ori subsets and saturation checks |
| `track1_other_fields.csv`, `track1_other_fields_matches.csv`, `track1_other_fields_all_subsets.csv.gz` | Other public Roman fields |
| `track1_survey_footprints.csv`, `track1_survey_footprints_matches.csv`, `track1_survey_footprints_all_subsets.csv.gz` | Fallback Track 1 |
| `plates/` | 35 PNG files, listed below |

Plates and the product each comes from:

- **Orion Trapezium.** `plates/track1_orion_trapezium_{f062,f106,f158,f213}_{clean,clean_x6,annotated}.png` and `plates/track1_orion_trapezium_diagnostics.png`, from single L2 exposures of program 1083.
- **Carina Track 1.** `plates/track1_carina_WDS10358-5814_*` and `plates/track1_carina_WDS10374-5837_*` (clean, enlarged clean, annotated, diagnostics), from the release TIFF.
- **Carina near misses.** `plates/track2_nearmiss_NM-1_*` and `plates/track2_nearmiss_NM-2_*`, from the release TIFF.
- **Saturation panels.** `plates/{NM-1,NM-2,T1-WDS10358-5814,T1-WDS10374-5837}_L2_pixels.png`, from L2 exposures of program 1059 with the saturation flag.
- **T2-SURVEY-1.** `plates/track2_survey_T2-SURVEY-1_gaia_chart.png` (a chart drawn from the Gaia catalogue, not an image) and `plates/track2_survey_T2-SURVEY-1_diagnostics.png`.

Elsewhere:

- **Scripts:** `code/trapezium/` (`00_...py` to `23_...py`, libraries, `run_all.sh`).
- **Raw query responses and the machine-readable log:** `work/trapezium/queries/` (`QUERY_LOG.jsonl`).
- **Images:** `work/trapezium/images/`. Total disk use is 3.2 GB.

The credit line printed on the release page, used on the Carina plates, is: "Image: NASA, STScI, Caltech/IPAC; Image Processing: Joseph DePasquale (STScI), Alyssa Pagan (STScI), Robert Hurt (Caltech/IPAC), Dario Fadda (STScI), Maxime Rizzo (NASA-GSFC)". The Orion plates are made from public calibrated data and have no release credit line.
