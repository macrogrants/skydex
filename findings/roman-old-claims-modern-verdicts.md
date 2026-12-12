---
id: roman-old-claims-modern-verdicts
name: "Old claims, modern verdicts: pre-1992 catalogue statements tested on Roman commissioning images"
batch_count: 8
short_description: "Old star and dust-cloud claims from 1934 to 1992 papers checked on Roman images: some confirmed, some wrong"
subtitle: "Luyten motions, Haro-Luyten blue objects, Hodge's LMC dark clouds, Milburn's double · Roman programs 1006, 1020, 1087, 1089"
claim: "Statements about specific objects in old, little-cited papers and catalogues (1934 to 1992) were tested against Roman WFI commissioning images with predictions written before each cutout was opened. Measured: the catalogued motion of LP 938-40 (NLTT 3034, 205 mas/yr at 259 deg) is wrong, since the only star at that place moves 42.8 +/- 0.6 mas/yr at 212 deg from Gaia 2016.0 to Roman 2026.85; Luyten's motion of LP 182-39 (257 at 215) agrees with Roman minus Gaia (253 at 213) for a star with no Gaia DR3 motion; the Haro-Luyten objects PHL 269 and PHL 284, found through E. Chavira's 1992 chart, are the known quasar SDSS J222634.26-082033.5 and the known DA white dwarf GALEX J222916.1-084843, cross-identifications that SIMBAD and NED do not hold; four of P. W. Hodge's 1972 and 1988 LMC dark clouds show the predicted reddening of background stars against 200 control patches, six do not."
claim_type: "independent test of published claims (pre-registered): two new cross-identifications, one catalogue motion refuted, the rest confirmations, refinements and nulls"
status: candidate
kind: catalogue-claim-verification
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: "findings/assets/roman-old-claims-modern-verdicts/hero.webp"
  figure_caption: "(a) Proper motions in mas/yr. Dashed arrows: Luyten's catalogued motions. Open squares: first-epoch sky-survey plate (1953, 1976) to Gaia DR3 2016.0. Filled circles: Gaia 2016.0 to Roman 2026.84-2026.85 (LP 182-39 one F146 exposure; LP 938-40 nine exposures in F062, F158, F184). LP 182-39 agrees with the claim; LP 938-40 moves at a fifth of it. (b) Roman program 1020 colours of the stars E. Chavira's 1992 chart marks as PHL objects, against 26 comparison stars in the same images: PHL 269 is flat (a quasar), PHL 284 is very blue (a white dwarf), PHL 5166 and PHL 5209 lie among ordinary stars. (c) Hodge's LMC dark clouds, third (deciding) run: maximum F062-F158 colour excess of upper-main-sequence stars within 2 arcmin of the printed place, with its bootstrap error; bars: 95th percentile of 200 control patches of the same size; crosses: the excess Hodge's opacity class requires. Green: confirmed; orange: reddening smaller than the class implies; grey: not confirmed."
  cutouts:
    - src: "findings/assets/roman-old-claims-modern-verdicts/lp938-40_panel.webp"
      label: "LP 938-40 · Roman F062, F158, F184 (2026-11-05) and DSS 1976, 1990 · 40 arcsec · cross at the Gaia star"
    - src: "findings/assets/roman-old-claims-modern-verdicts/lp182-39_panel.webp"
      label: "LP 182-39 · Roman F146 (2026-11-03) · 16 arcsec · cross at the Gaia 2016.0 place; the star is 2.7 arcsec south-west"
    - src: "findings/assets/roman-old-claims-modern-verdicts/phl269_chart.webp"
      label: "PHL 269 · Chavira 1992 chart Fig. 6 with Gaia stars overlaid after an astrometric solution (rms 5.6 arcsec)"
    - src: "findings/assets/roman-old-claims-modern-verdicts/phl284_chart.webp"
      label: "PHL 284 · Chavira 1992 chart Fig. 6 with Gaia stars overlaid"
    - src: "findings/assets/roman-old-claims-modern-verdicts/hodge_colour_map.webp"
      label: "LMC bar, program 1006 · median F062-F158 of upper-main-sequence stars, 20 arcsec cells, Hodge's printed places marked"
summary_rows:
  - label: LP 938-40 = NLTT 3034
    value: "42.8 +/- 0.6 mas/yr at 211.9 deg (claim 205 at 259)"
    dim: "Gaia DR3 5001565905265565696 · Gaia 2016.0 to Roman 2026.85, 9 exposures · UKST 1976 plate to Gaia 45 +/- 7 at 215 · refuted as catalogued"
  - label: LP 182-39 = NLTT 47343
    value: "253 mas/yr at 213 deg (claim 257 at 215)"
    dim: "Gaia DR3 2131489950004199296 has no motion · Roman minus Gaia, 1 saturated exposure · POSS-I 1953 to Gaia 253 +/- 7 at 211 · LSPM already gives 254"
  - label: PHL 269
    value: "= SDSS J222634.26-082033.5, quasar"
    dim: "Chavira 1992 Fig. 6 tick 2.4 arcsec from it · Roman F062-F213 = -0.08 AB, flat · new cross-identification"
  - label: PHL 284
    value: "= GALEX J222916.1-084843, DA white dwarf"
    dim: "Gaia DR3 2621218231511293952 · Roman F062-F213 = -2.43 AB, bluest of all stars measured · new cross-identification"
  - label: PHL 5166, PHL 5209
    value: "charted stars are not blue"
    dim: "F062-F213 = -0.61, -0.65, among 26 control stars · Gaia BP-RP 0.80, 0.82"
  - label: LP 41-509
    value: "white dwarf; 41 +/- 7 mas/yr, not 90"
    dim: "Gaia DR3 1696942338859735680 (37.2 mas/yr) · Luyten's colour class right, motion 2.4 times too large"
  - label: Hodge LMC dark clouds
    value: "4 confirmed cleanly, 2 with caveats, 1 weaker than its class, 6 not confirmed"
    dim: "13 testable of 18 places in the photometry area · 7 with control probability <= 0.05 where 0.65 are expected by chance · upper-main-sequence stars, program 1006"
  - label: MLB 861 (Milburn 1934)
    value: "no pair of magnitudes 9.5 and 10.0 at 5.6 arcsec, 114 deg"
    dim: "Gaia DR3 within 1.5 deg: one such pair, 21.5 arcmin away and 3.5 mag fainter"
identifiers:
  - "LP 938-40 = NLTT 3034 = Gaia DR3 5001565905265565696"
  - "LP 182-39 = NLTT 47343 = LSPM J1901+4745 = Gaia DR3 2131489950004199296"
  - "PHL 269 = SDSS J222634.26-082033.5 = Gaia DR3 2621462460531787520"
  - "PHL 284 = GALEX J222916.1-084843 = Gaia DR3 2621218231511293952"
  - "LP 41-509 = WD J151812.55+720211.83 = Gaia DR3 1696942338859735680"
  - "MLB 861, ALI 389, BRT 2223, ARA 1218 (WDS)"
  - "Hodge 1972 Nos. 14, 17, 20, 21, 23, 24; Hodge 1988 Nos. 30, 31, 33, 34, 36, 37, 38, 39, 40, 43, 44, 48"
reproduce:
  command: "sh findings/code/roman-old-claims-modern-verdicts/run_all.sh"
  files:
    - path: findings/code/roman-old-claims-modern-verdicts/tested_objects.csv
      label: "one row per tested object: position used, verdict"
    - path: findings/code/roman-old-claims-modern-verdicts/result_tables.txt
      label: "verdicts, Roman and plate motions, PHL photometry, the three Hodge runs, latent-image check (concatenated tables)"
    - path: findings/code/roman-old-claims-modern-verdicts/run_all.sh
      label: "commands in order"
  repo: null
  data_inputs: "Roman WFI public L2 calibrated images and L4 catalogues, s3://stpubdata/roman/public/ (programs 1006, 1020, 1087, 1089; anonymous HTTPS). Gaia DR3 (ESA archive TAP), VizieR (LSPM-North, UCAC4, UCAC5, NOMAD, PPMXL, CatWISE2020, NLTT, WDS, NSV), SIMBAD, NED, Digitized Sky Survey, ADS scans of the old papers."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1006 'CAR-138: WFI photometric and astrometric performance' (PI Andrea Bellini), 1020 'CAR-168: Backgrounds' (PI Thomas Barclay), 1087 'CAR-916.4: Kepler mega tile' and 1089 'CAR-922: Gap Filling Opportunities 1' (PI Christina Hedges), data processed and served by the Roman Science Operations Center at STScI (MAST); Gaia DR3 (ESA); Digitized Sky Survey (STScI; POSS-I, POSS-II and UK Schmidt plates). Old observations: W. J. Luyten (Palomar Schmidt plate pairs), G. Haro and W. J. Luyten (Palomar Schmidt three-image plates), E. Chavira (charts), P. W. Hodge (Curtis Schmidt, ADH Schmidt and CTIO 4-m plates), W. Milburn (micrometer, 1933)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"
known_check:
  date: "2026-12-12"
  sources:
    - "SIMBAD (Harvard mirror TAP): PHL 269 and PHL 284 names are attached to no object; their positions hold SDSS J222634.26-082033.5 (QSO, 20 references) and GALEX J222916.1-084843 (WD*, DA, 8 references). Name-lookup controls 3C 273 and PHL 1811 resolved."
    - "NED: same result for the PHL names."
    - "VizieR, 30 arcsec cones: LP 182-39 is LSPM J1901+4745 (254 mas/yr), UCAC4 (-132, -217), UCAC5 (-142, -227), NOMAD (-128, -212). LP 938-40: PPMXL (-20, -37) for the same star; no LSPM, UCAC5 or rNLTT entry."
    - "Gaia DR3 by motion around LP 938-40: no star within 1 or 4 degrees with a motion within 35 per cent of 205 mas/yr at 259 deg."
    - "Skydex index (639 findings, built 2026-12-12; re-matched 19:44Z, and again against a 657-finding build at review with no new match): LP 41-509 and the PHL 284 white dwarf are rows of roman-white-dwarf-infrared-excess-search (as white dwarfs, without the Luyten or PHL names); NSV 20739 and NSV 20746 are rows of roman-m13-periodic-variable-candidates; no match for LP 938-40, LP 182-39, PHL 269 or the Hodge clouds."
  result: "Two cross-identifications (PHL 269, PHL 284) and the refutation of the NLTT motion of LP 938-40 were not found in the sources checked. The LP 182-39 motion and the white-dwarf nature of LP 41-509 and PHL 284's counterpart are already known."
---

## What was done
A long list of 7,944 object-claim pairs from papers before about 1990 (SIMBAD references and old VizieR catalogues) was cut to the
objects inside the public Roman commissioning footprint whose old statement Roman can check. A shortlist of eight groups was written,
with a prediction for each object, before any Roman cutout of a target was opened; eight dated amendments record every later change
and what had already been seen. The old page was opened and read where the scan service delivered it (Chavira 1992; Hodge 1972 and 1988;
Milburn 1934); otherwise the statement is the catalogue row at CDS and this is said for each object. Each object has a sheet with the
claim, prediction, data, measurement, modern catalogues and verdict.

## Measured
- **LP 938-40 = NLTT 3034.** Claim (NLTT row, from W. J. Luyten's Palomar plate pairs): R 17.7, 0.205 arcsec/yr at 259 deg. The only star of
  that brightness at the place is Gaia DR3 5001565905265565696 (G 17.37, 5 arcsec away). Roman program 1089 (2026-11-05, nine exposures,
  F062, F158, F184, detector 6, four reference stars) minus Gaia 2016.0 gives 42.8 +/- 0.6 mas/yr at 211.9 deg (Gaia 42.6 at 212). The UK
  Schmidt plate of 1976-11-22 to Gaia gives 45 +/- 7 at 215. At the place Luyten's motion predicts for 2026.85, about 1.9 arcsec west of the star,
  nothing brighter than about AB 24 is in the Roman images. No Gaia star within 4 degrees has the claimed motion.
- **LP 182-39 = NLTT 47343.** Claim: pg 17.5, 0.257 arcsec/yr at 215 deg. Gaia DR3 2131489950004199296 has a two-parameter solution only (no
  motion; ipd_frac_multi_peak 38). Roman program 1087 F146 (2026-11-03, one 28 s exposure, saturated core, six reference stars) minus Gaia
  2016.0: (-1.489, -2.305) arcsec east and north, i.e. 253 mas/yr at 212.9 deg; the statistical error from the reference stars is about 2 mas/yr,
  and a saturated centroid in a single exposure may add up to about 10 mas/yr. POSS-I red 1953 to Gaia gives 253 +/- 7 at 211.
- **PHL 269 and PHL 284.** Haro & Luyten (1962, Bol. Obs. Tonantzintla Tacubaya 3, 37; scan not available, catalogue row used) list both as
  "very definitely blue stars"; E. Chavira (1992, Rev. Mex. Astron. Astrofis. 24, 139, Table 1 p. 139) gives PHL 269 at 22 23.9 -08 36 (1950),
  mpg 19.0, B-V -0.2, U-B -0.3 and PHL 284 at 22 26.6 -09 04, mpg 18.9, B-V -0.2, U-B -0.2, with identification chart Fig. 6. The chart was
  solved against 142 Gaia stars (rms 5.6 arcsec). The PHL 269 tick falls 2.4 arcsec from Gaia DR3 2621462460531787520 (no motion, no parallax);
  in Roman program 1020 (seven filters, 2026-10-25) it is unresolved with F062-F213 = -0.08 AB and F158-F213 = -0.30, redder in F158-F213 than all 26
  comparison stars (-0.35 to -0.62). The only blue source near the PHL 284 tick, Gaia DR3 2621218231511293952 (parallax 2.61 +/- 0.27 mas), has F062-F213 = -2.43.
- **PHL 5166, PHL 5209** (Table 3, "bluish or white stars"): the charted stars have F062-F213 = -0.61 and -0.65, like the comparison stars.
  A white-dwarf candidate (Gaia DR3 2621425283295200768, G 19.39) lies 95 arcsec from the PHL 5209 tick, 1.5 mag fainter than catalogued.
- **Hodge's LMC dark clouds** (Hodge 1972, PASP 84, 365, Table I; Hodge 1988, PASP 100, 346, Table II; both read). Statistic: maximum colour
  excess F062-F158 of upper-main-sequence stars (520,188 stars, program 1006 eight-band table) in a patch of the catalogued size within 2 arcmin
  of the printed place, against the same scan at 200 random control centres. Of 27 clouds listed in the field, 18 printed places fall in the photometry
  area and 13 of these were testable (the others lie in detector gaps). Confirmed with the
  excess the opacity class requires and control probability <= 0.05: Hodge 1988 Nos. 38 and 40 (0.40 mag each; classes 3-5 and 4), Hodge 1972
  Nos. 17 and 20 (0.15 and 0.12 mag). Confirmed with caveats: 1988 No. 39 (maximum 134 arcsec from the printed place, at the edge of the scan)
  and 1972 No. 23 (excess 1.2 times its error, 45 stars). 1972 No. 21: reddening present (0.25 mag) but less than its class 3 requires, also at
  the scan edge. Not confirmed: 1988 Nos. 33, 36, 37, 43, 44 and 1972 No. 14. Seven of 13 have control probability <= 0.05 where 0.65 are
  expected by chance.
- **Doubles.** MLB 861 (Milburn 1934, MNRAS 94, 255, p. 257, row 861: 114.1 deg, 5.64 arcsec, magnitudes 9.5 and 10.0, 1933.664): no pair with
  those magnitudes, separation and angle within 1.5 degrees in Gaia DR3; the only geometric match is 21.5 arcmin away and 3.5 mag fainter.
  ALI 389 (WDS row only): no star of magnitude about 12.8 at 10.3 arcsec, 61 deg, in Gaia or Roman.
- **LP 41-509** (Luyten: pg 16.4, colour class a, 0.09 arcsec/yr at 292): the star is the known white dwarf Gaia DR3 1696942338859735680;
  POSS-I 1953 to Gaia gives 41 +/- 7 mas/yr at 287 (Gaia 37.2).
- **Controls.** Plate-to-Gaia motions of LP 230-30, LP 275-77, LP 229-36 and G 205-40 agree with their catalogued motions within 11 per cent (three of them within 4 per cent).
  The Roman reference stars around LP 182-39 and LP 938-40 scatter by 0.005 to 0.02 arcsec.
- **Latent images.** Every Roman measurement above rests on one date. For each exposure used for LP 182-39, LP 938-40, PHL 269 and PHL 284 the
  same detector pixel was examined in the one or two preceding exposures for saturated or bright pixels (48 predecessor checks).
  45 are clean. The 3 flagged ones are the second exposures of the LP 938-40 dither sequences in F062, F158 and F184, whose predecessor
  pixel holds LP 938-40 itself (peaks 768, 567 and 274 DN/s, equal to the star's own peaks in those exposures); a latent of an AB 17.5
  star is about 10 mag fainter than the star and cannot shift its centroid, and the first and third exposures, with clean predecessors,
  give the same motion. Table: latent_check_draft.csv in result_tables.txt. In addition, all four are catalogued Gaia sources at the positions Gaia predicts, which a latent image fixed to a detector
  pixel cannot imitate.

## Inferred
- NLTT 3034's catalogued motion is wrong: either Luyten measured a different image, or the motion was mis-recorded. Which of these cannot be
  told from the catalogue row; the printed NLTT volume was not read.
- PHL 269 is a quasar that Haro and Luyten classed as a blue star, a known fate of PHL objects; PHL 284 is a hot white dwarf, as they said.
- For Hodge's clouds, "not confirmed" means no excess above the control scatter at the stated sensitivity, not proof that no dust is there:
  the small class 1 and 2 clouds need an excess of only 0.08 mag, below the control 95th percentiles (0.10 to 0.27 mag).

## Already known and repeated
The motion of LP 182-39 is in LSPM-North, UCAC4 and UCAC5; Roman adds only a 2026 position for a star without a Gaia DR3 motion. The white
dwarfs behind LP 41-509 and PHL 284 are catalogued and already appear in the Skydex entry roman-white-dwarf-infrared-excess-search. The
Byurakan variables NSV 20739 and NSV 20746 near M13 (no variability above 0.02 mag in 720 and 728 Roman exposures, claimed amplitudes 1.4 and
1.0 mag) repeat roman-m13-periodic-variable-candidates and are not counted as a result here. WDS already flags MLB 861 and ALI 389 as dubious.

## Left out or not checked
- Group E (six Arp-Madore peculiar-galaxy notes) was judged by eye only and is not claimed. Groups G (two old "novae") and H (Reipurth's
  small nebulae) were not tested. BRT 2223 and ARA 1218: no companion established; two pixel-level companion tests failed their own controls
  (they did not recover the known 0.5 arcsec pair G 205-40), so nothing is claimed about close companions; the third planned test (core shape) was not run.
- LP 44-41, LP 44-55, LP 44-90, LP 38-54 and LP 757-555 were not recovered (no star with the claimed motion and magnitude; for LP 44-41 a
  Pan-STARRS1 to Roman search found 2 candidates in the claimed direction against 2 in the reversed direction). PHL 5143 is identified by
  colour only.
- Haro & Luyten 1962, the LP and NLTT volumes, Arp & Madore 1987, Barton's, Ali's and Aravamudan's lists and Oganesyan's papers were not
  opened; those claims rest on catalogue rows.
- The verdict words for the Luyten motions (confirmed within 25 per cent, refuted below half) were written after the plate-to-Gaia motions had
  been seen; the measurement method was fixed before. For Hodge's clouds the first two statistics were under-powered and the third was added
  after seeing them; the verdicts use the third, as fixed before it ran. The Transient Name Server was not checked (no transient is claimed).

## Corrections
