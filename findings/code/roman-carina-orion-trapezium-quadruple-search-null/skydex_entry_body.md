## Evidence
This is a non-detection with stated sensitivity. Nothing here is a detection, and nothing is called a candidate.

- **What was looked for.** Four stars with comparable mutual separations (a Trapezium-type, non-hierarchical arrangement) that share one distance and motion and stand apart from other co-moving stars, inside Roman Space Telescope imagery. Such systems are of interest as test cases for four-body dynamics. The search is astrometric: Gaia DR3 supplies the parallaxes and proper motions, and the Roman images define the footprint and show the stars.
- **Result.** No quartet passes in the Roman Carina Nebula Complex release image or in the Roman program 1083 Orion field. The number of co-moving groups is what scrambled catalogues of the same stars give, so the co-moving groups that do exist are what cluster members produce by chance. Where real and control counts differ is stated under the table.
- **Rules fixed first.** Cuts, controls and ranking were written to `rules_and_amendments.md` at 2026-12-11T22:30Z, before any search. A dry run on partial Gaia data at 22:52Z is recorded there. Later changes are listed under "Amendments" below with what had been seen at each.
- **Imagery.** (1) Release STScI 2026-211a, the full-resolution TIFF (45680 x 28406 px, 0.110 arcsec per px), a colour composite of program 1059 (2026-10-23). (2) Calibrated detector images of program 1083, visit `r0108303`, around the Orion Nebula (2,160 detector-exposures, 2026-10-08, 294 s; F062, F106, F158, F213, F146); the footprint is the union of detector outlines with a 50 px margin.
- **Astrometry of the release image.** Fitted here against @@wcs_n@@ Gaia DR3 stars moved to epoch 2026.81 (tangent projection plus a 4th-order correction chosen by cross-validation): rms @@wcs_rms@@ px = @@wcs_mas@@ mas radial; medians in 12 x 8 cells within @@wcs_cell@@ px. The shipped WCS already had an rms of 0.154 px. Calibrated images use each exposure's pipeline WCS; a check with 40 unsaturated Gaia stars gives median offsets of (-0.04, +0.01) px in two Carina exposures and (@@ori_dx@@, @@ori_dy@@) px (rms @@ori_rms@@ px) in the Orion F213 reference exposure.
- **Cuts, in order.** Stars: Gaia DR3 with five or six astrometric parameters and parallax over error at least 5 (at least 3.5 for G > 16.5 in quartets at the Carina distance). Groups: all six separations at most 15 arcsec; smallest at least 0.7 arcsec; largest over smallest at most 3, or at most 4 if second-smallest over smallest is below 2; projected size at most 15 arcsec at the Carina distance or 30,000 AU elsewhere; joint chi-squared of parallax and proper motion about the group mean with a 2 km/s internal floor, p at least 0.01 (9 degrees of freedom); no other co-moving star within 2.5 group radii and within 1.5 mag of the faintest member; chance probability P(N >= 3) below 1e-3 from the density of co-moving stars in the annulus from 3 to 12 group radii.

**Real against control, by stage** (controls: mean and standard deviation of 200 realisations; C2 shuffles the astrometry among stars of like magnitude inside 5 arcmin cells, C3 moves every star by 20 to 60 arcsec; C1, a whole-field shuffle, is in the attached tables).

| Stage | Carina real | Carina C2 | Carina C3 | Orion real | Orion C2 | Orion C3 |
|---|---|---|---|---|---|---|
| Eligible stars in the footprint | @@carina_S2@@ | | | @@orion_S2@@ | | |
| Four-star subsets within 15 arcsec | @@carina_G0@@ | @@carina_C2_G0@@ | @@carina_C3_G0@@ | @@orion_G0@@ | @@orion_C2_G0@@ | @@orion_C3_G0@@ |
| Non-hierarchical and within the size limit | @@carina_G3@@ | @@carina_C2_G3@@ | @@carina_C3_G3@@ | @@orion_G3@@ | @@orion_C2_G3@@ | @@orion_C3_G3@@ |
| One parallax and proper motion | @@carina_K1R@@ | @@carina_C2_K1R@@ | @@carina_C3_K1R@@ | @@orion_K1R@@ | @@orion_C2_K1R@@ | @@orion_C3_K1R@@ |
| Isolated | @@carina_I1@@ | @@carina_C2_I1@@ | @@carina_C3_I1@@ | @@orion_I1@@ | @@orion_C2_I1@@ | @@orion_C3_I1@@ |
| Chance probability below 1e-3 (survivors) | **@@carina_FINAL@@** | @@carina_C2_FIN@@ | @@carina_C3_FIN@@ | **@@orion_FINAL@@** | @@orion_C2_FIN@@ | @@orion_C3_FIN@@ |

- **Where real and control differ.** From the non-hierarchical stage to the co-moving stage every real count lies within @@zmax_mid@@ standard deviations of both local controls in both fields. Two differences are larger. (1) In Carina the purely geometric count of C2 is @@car_C2_G0_z@@ standard deviations above the real one (@@car_C2_G0_le@@ of 200 realisations at or below the real count). C2 shuffles the astrometry and with it which stars are eligible, so its eligible stars sit differently on the sky from the real ones; the cause was not investigated. C3, which keeps each star's astrometry, agrees with the real count. (2) Carina has 3 isolated quartets against 1.4 and 0.8 expected; @@car_C2_I1_ge@@ (C2) and @@car_C3_I1_ge@@ (C3) of 200 realisations have 3 or more. All three fail the chance-probability cut, and the controls' own survivor counts (0.04 and 0.25) are not exceeded.
- The whole-field shuffle (C1) gives @@carina_C1_K1R_m@@ co-moving quartets per realisation in Carina and @@orion_C1_K1R_m@@ in Orion, far below the real counts: the real co-moving quartets come from the clusters' common motion, which the local controls keep and the whole-field shuffle destroys.
- With a looser isolation rule (only neighbours of comparable astrometric quality count) the result is the same: 0 survivors in both fields, against @@carina_C2_FINB_m@@ and @@carina_C3_FINB_m@@ (Carina) and @@orion_C2_FINB_m@@ and @@orion_C3_FINB_m@@ (Orion) in the controls.

**Injection and recovery** (1,000 synthetic co-moving quartets per field, placed at random in the footprint with the astrometric errors of real stars of the same magnitude and 1 km/s internal dispersion; fraction passing every cut, by G of the faintest member).

| Field | 11 to 13 | 13 to 14 | 14 to 15 | 15 to 16 | 16 to 17 | 17 to 18 | 18 to 19.1 | All |
|---|---|---|---|---|---|---|---|---|
| Carina (@@carina_inj_d@@ pc) | @@carina_inj_11_13@@ | @@carina_inj_13_14@@ | @@carina_inj_14_15@@ | @@carina_inj_15_16@@ | @@carina_inj_16_17@@ | @@carina_inj_17_18@@ | @@carina_inj_18_19p1@@ | @@carina_inj_final@@ of 1,000 |
| Orion (@@orion_inj_d@@ pc) | @@orion_inj_11_13@@ | @@orion_inj_13_14@@ | @@orion_inj_14_15@@ | @@orion_inj_15_16@@ | @@orion_inj_16_17@@ | @@orion_inj_17_18@@ | @@orion_inj_18_19p1@@ | @@orion_inj_final@@ of 1,000 |

These are upper bounds: the injected stars inherit real Gaia errors but not Gaia's incompleteness for close pairs or in bright nebulosity.

**Catalogued systems inside Roman images.** Catalogues: WDS (`B/wds`), Multiple Star Catalog (`J/ApJS/235/6`), Salukvadze 1978 (`I/134`; `V/44` was not found on any reachable host), Abt and Corbally 2000 (`J/ApJ/541/841`), SIMBAD. Each component was matched to a Gaia DR3 source within 1.5 arcsec and the same tests applied, with the size limit as written in the rules (15 arcsec at the Carina distance, 30,000 AU elsewhere).

| System | Roman imagery | Outcome |
|---|---|---|
| WDS 10358-5814, in NGC 3293: the one system with exactly four catalogued components in the Carina image (28 WDS systems lie in the image) | Carina release image | Fails. Astrometry is consistent (chi2 18.0 for 9 dof) but largest/smallest separation is 6.36, the largest is 15.39 arcsec, one co-moving neighbour, P_false 0.011 |
| WDS 10374-5837 = HD 92206, six catalogued components; A, B, C, D tested for information | Carina release image | Fails: ratio 3.45 with a close pair, 18.43 arcsec, two co-moving neighbours |
| WDS 05182-6914 (LMC; Salukvadze 05189S6920) | programs 1006 and six others | Not testable: one component has no Gaia source within 1.5 arcsec |
| WDS 19429+4043 (Salukvadze 19396N4029) | program 1087 | Fails: ratio 84.6, chi2 9074 |
| WDS 09247+2641 (Abt and Corbally Trap 344 = HD 81162) | program 1020 | Not testable: two components share one Gaia source |
| WDS 19355+4626 (Trap 714 = HD 185116) | programs 1007, 1043, 1087 | Not testable: two components have no Gaia source within 1.5 arcsec |
| WDS 19238+3942, 18480+4352, 19208+3739 (15, 8 and 11 components) | program 1087 | No four-star subset passes |
| WDS 05353-0523 = theta1 Ori (42 components) | program 1083 | Not a quadruple; see the worked example below |

**Amendments, with what had been seen.**

| Time (UTC) | Change | Made |
|---|---|---|
| 2026-12-11T23:00Z | Control realisations raised from 20 to 200 | after the real Carina cut flow was seen; no cut changed |
| 2026-12-11T23:10Z | A Gaia source is assigned to only one catalogued component; subsets of systems with more than four components are tested for information and summarised by counts | after a first run listed one subset twice |
| 2026-12-11T23:22Z | Orion field of program 1083 added, every cut unchanged; separations stay at 15 arcsec (about 6,000 AU); the relaxed-parallax rule is not used there | after the Carina result and after theta1 Ori had been tested as a catalogued system; before the Orion blind search |
| 2026-12-12T00:12Z | Planned survey regions (no Roman image) examined as a fallback: catalogued systems in the regions of programs 1400, 1420, 1430, and a blind search in 14 single-pointing deep fields of program 1430 with 50 realisations of C2 and C3 per field and no relaxed-parallax stars | the catalogued-system part after about ten log lines (all failures) had been seen; the blind-search part before any Gaia data of those fields were downloaded |

Changes that touch no cut: the centroiding used for the release-image astrometry (the display stretch clips the cores of 91% of Gaia stars); one Gaia download repeated after the service cut it at 50,000 rows, before any result of that field was examined. Two bugs were fixed before any affected number was used (an epoch passed where an epoch difference was expected in two plotting routines; source identifiers losing precision in a CSV file).

## Worked example of the test: theta1 Ori (not a finding)
The Orion Trapezium lies inside ten calibrated exposures of program 1083; it and its components have been known for centuries, and nothing below is new. It is included because it shows what the test does on a famous non-hierarchical system.

- The WDS lists 42 components, 16 of which (at the top level) have their own Gaia DR3 source. Of 1,820 four-star subsets, 715 have four full astrometric solutions, 299 pass the geometric cuts, 89 also pass the kinematic cut and 1 passes every test: {A, B, C, E} (chi2 2.7 for 9 dof; separations 4.5 to 16.9 arcsec). One pass among 715 testable subsets is not evidence for that subset.
- The classical {A, B, C, D} fails (chi2 55.4) only because the Gaia DR3 parallax of D, 2.282 +/- 0.035 mas, differs from those of A, B, C and E (2.50 to 2.66 mas). Every component is itself a close multiple, RUWE is 1.46 to 1.50 for A, B and E, and the field is bright nebulosity, so the parallax of D may be an artefact.
- Radio interferometry gives the distance of the cluster independently: 388 +/- 5 pc (Kounkel et al. 2017, arXiv:1609.04041, VLBA) and 414 +/- 7 pc (Menten et al. 2007, arXiv:0709.0485). The test here did not use these. For scale, 388 pc is a parallax of 2.58 mas and 414 pc is 2.42 mas; the mean of A, B, C, E is 2.62 mas.
- Published dynamics that this entry does not add to. Component E was reported as escaping by Allen et al. (1974) and Olivares et al. (2013), with support from the radial velocity of Costero et al. (2008); Costero et al. (2025, arXiv:2511.03067) use the Gaia DR3 proper motions of E and A (the same values as here) and VLBA data and conclude that E is probably not escaping. Allen et al. (2017, arXiv:1701.03440) integrate ensembles mimicking the system and find dynamical lifetimes of 10 to 50 thousand years. Maiz Apellaniz et al. (2021, arXiv:2110.08022) propose from Gaia EDR3 that component F was ejected.
- All five stars have saturated cores in all ten Roman exposures. The figure of this entry (`orion_trapezium_ABCD.pdf`, drawn by `24_orion_figure_data.py` and `25_orion_figure.py`) shows the Roman image with the Gaia geometry, relative motions and parallaxes.

## By-product with no Roman image: T2-SURVEY-1 (not a candidate)
The fallback search of 14 planned deep fields of the Roman Galactic Plane Survey (program 1430; no Roman image exists) returned one quartet, in the field "NGC 5269 + NGC 5281": Gaia DR3 5864667964577792896, 5864667964577793280, 5864667960245204608 and 5864667960245862912, G 15.4 to 17.2, separations 5.35 to 14.00 arcsec at about 1,610 pc, chi2 16.0 for 9 dof, P_false 1.7e-4. It is not called a candidate. Scrambled catalogues of the same fields return a passing quartet in @@sv_C2p@@% (C2) and @@sv_C3p@@% (C3) of trials; Hunt and Reffert (2023) assign two of the stars to NGC 5281 and one to NGC 5269; its proper motion is that of the bulk of the field. Summed over everything searched (Carina, Orion and the 14 fields) the controls expect @@tot_C2@@ (C2) to @@tot_C3@@ (C3) passing quartets, so one is what chance gives. In the catalogued-system part of the fallback, none of 58 classical Trapezium-catalogue entries inside planned regions passes.

## Measured
- Stars: Gaia DR3 sources in the padded footprints, @@carina_S0@@ (Carina) and @@orion_S0@@ (Orion); eligible and inside the footprint, @@carina_S2@@ and @@orion_S2@@.
- Groups by stage, real and control: the table above; every control realisation is in `controls_per_realisation.csv`.
- Nearest misses (not candidates), with source identifiers, positions, pixel coordinates, parallaxes, proper motions, magnitudes and RUWE of every star: `track2_near_misses.md` (Carina, six) and `track2_near_misses_orion.md` (Orion, five). The nearest, NM-1 (centroid 158.98857, -58.25068; G 12.8 to 14.9; separations 4.41 to 11.07 arcsec; chi2 13.0), passes isolation and fails the chance-probability cut with 0.0024; NM-2 fails it with 0.0028. In Orion every co-moving quartet has at least one co-moving neighbour.
- Roman pixels: every star of NM-1, NM-2 and the two Carina catalogued systems has a saturated core in all eight filters of the calibrated images of program 1059 and is clipped in the release image.
- Catalogued systems: component-by-component Gaia matches and test values in `track1_tested_systems.md`, `track1_orion_trapezium.md`, `track1_other_fields.csv`.
- Queries: @@q_n@@ logged records between @@q_first@@ and @@q_last@@ (`query_log.md`, summarised by service in `query_log_summary.csv`).

## Inferred
- The null bounds the number of four-star groups that satisfy every cut, at the recovery fractions above: none among stars brighter than about G 17.5 with separations of 0.7 to 15 arcsec in either field. At the adopted Carina distance of 2,350 pc that is 1,600 to 35,000 AU; in Orion (about 390 pc) it is about 270 to 6,000 AU.
- It bounds only what Gaia DR3 can test. A parallax error of 0.03 mas at Carina is about 170 pc along the line of sight, so "one distance" means agreement at that level and not membership of a system a fraction of a parsec across. Proper motions agree to within the 2 km/s floor. No radial velocities were used. Nothing here bears on whether any group is bound.
- Systems with a member fainter than Gaia's astrometric limit, closer than 0.7 arcsec, embedded in bright nebulosity, or wider than 15 arcsec are outside the search.

## Confidence
- That no quartet passes the written cuts in the two fields: computed, and reproducible from the attached scripts.
- That the real counts match the controls: computed from 200 realisations per control, with the two differences stated under the cut-flow table. The real number of survivors (0) is the most likely control outcome in every case (controls expect @@exp_lo@@ to @@exp_hi@@).
- The recovery fractions are upper bounds for the reason given above; how far Gaia's close-pair incompleteness lowers them was not measured.
- The cuts are one reasonable definition of a Trapezium-type group; a different limit on the separation ratio or on isolation would give different near misses. Two were written down in advance (a primary and a secondary tier) and both give zero.

## Left out
- **Other public Roman fields were not blind-searched.** Only the Carina release image and the Orion field were; other programs (for example 1053 and 1054 in the Galactic plane and bulge) were checked for catalogued Trapezium positions only.
- **Orion beyond 15 arcsec.** Quartets wider than about 6,000 AU in Orion were not searched.
- **Fallback coverage.** The wide-area regions of programs 1430 and 1400, the time-domain mosaics of 1430, the bulge fields of 1420 and program 1410 were not blind-searched; the catalogued-system test there covers only the two classical Trapezium catalogues; no injections were run for the fallback fields; roll angle, detector gaps and the as-flown schedule are not modelled.
- **Services.** The Strasbourg VizieR and SIMBAD services were unreachable on both days; the IDIA and CfA mirrors were used. The SIMBAD mirror returned HTTP 504 intermittently: identifiers of theta1 Ori B to E, the SIMBAD hierarchy of the Orion stars and the per-star identifier queries of T2-SURVEY-1 were not obtained.
- **Catalogues.** `V/44` (Salukvadze) was not found on any reachable host and the 1978 list `I/134` stands in for it, with positions derived from 1900 designations to 1 arcmin. Abt and Corbally (2000) has no row south of declination -29 degrees. El-Badry et al. (2021) resolves only on the CfA mirror and its distance coverage was not verified. The Carina membership catalogues do not cover T2-SURVEY-1.
- **Not testable.** Three catalogued quadruples inside Roman images could not be tested because a component has no separate Gaia DR3 source.
- **Photometry and velocities.** No radial velocities exist in Gaia DR3 for any listed star. Masses in the tables are main-sequence estimates from Gaia photometry only and are unreliable for the Orion stars.
- **Plates.** The Orion F062 and F158 plates and three diagnostic panels were produced by the same code as the plates that were inspected, but were not individually inspected. The pipeline's own WCS-fit figures for the Orion exposure are quoted as stored.
- **Reproduction.** `run_all.sh` lists every step in order and passes a syntax check; the steps were run one at a time, not through that file end to end. Bulky row dumps (all tested subsets of the large catalogued systems, the per-quartet tables, the raw query responses) are not attached; the scripts rebuild them.
- **Literature.** Allen et al. (1974), Costero et al. (2008) and Olivares et al. (2013) were not opened and are cited as described in Costero et al. (2025).

## Open questions
- Radial velocities of the four stars of NM-1, NM-2 and T2-SURVEY-1 would show whether any of them shares a space motion to better than the 2 km/s floor used here.
- Gaia DR4 astrometry would lower the faint limit and settle whether the DR3 parallax of theta1 Ori D is an artefact.
- Roman's own astrometry, once more epochs exist, reaches fainter and redder stars than Gaia in Carina; a search on Roman proper motions could test the embedded population this search cannot see.
- The same search on the other public Roman fields in the Galactic plane has not been done.

## Reproduce
`bash findings/code/@@ID@@/run_all.sh` from a directory holding the scripts lists and runs every step in order: release image and its WCS, Gaia download, search, controls, injections, catalogued systems, audit, plates, the Orion field, the fallback, and this entry (`30_skydex_draft.py`). Python 3.12 with numpy, scipy, pandas, astropy, asdf, roman_datamodels, requests, matplotlib and Pillow. The inputs are the public products named in `data_inputs`; the exact queries are in `query_log.md`.

## Corrections
- 2026-12-12: title reworded (it ended ": null result"); no change to the content.
