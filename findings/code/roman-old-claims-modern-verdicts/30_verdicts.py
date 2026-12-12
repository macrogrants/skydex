"""One table of verdicts and one sheet per tested object (deliverable of the old-papers search).

Inputs : results already on disk (see the 'evidence' field of each row); group A rows are built from the three Hodge runs
         (hodge/clouds.csv first run, hodge/allstar_clouds.csv second run, hodge/deep_clouds.csv third run).
Rule   : group A, a cloud is "confirmed as extinction" only if the third run confirms it (shortlist.md, amendment 05:30 UTC);
         the other groups use the verdict words of shortlist.md and its amendments, entered here by hand from the measured
         numbers in the evidence files. Measured facts and inferences are kept in separate fields.
Output : work/oldpapers/verdicts.csv, work/oldpapers/verdicts_summary.txt, work/oldpapers/sheets/<id>_sheet.md
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o

W = o.W; S = os.path.join(W, "sheets")

LUYTEN_SRC = ("Luyten, W. J., 'NLTT Catalogue' (1979-80) and the LP lists (University of Minnesota, 1963-1981); printed volumes "
              "not on ADS. Claim taken from the machine-readable catalogue rows at CDS (I/98A NLTT, III/70); catalogue row only.")
LUYTEN_OBS = "W. J. Luyten, from pairs of Palomar 48-inch Schmidt plates (POSS-I first epoch, 1950s; second epoch 12 to 20 years later)"
R = []


def add(**k):
    R.append(k)


# ------------------------------------------------------------------ group B
PHL_SRC = ("Haro, G. & Luyten, W. J. 1962, Bol. Obs. Tonantzintla y Tacubaya 3, 37 (1962BOTT....3...37H): scan could not be opened "
           "(HTTP 404/502, 2026-12-12); catalogue row CDS III/74. Identification chart and table read: Chavira, E. 1992, "
           "Identification charts of PHL objects IV. Plate centered at 22h 30m and -11.5 deg, Rev. Mex. Astron. Astrofis. 24, 139 (1992RMxAA..24..139C; single author, read on p. 139), Tables 1 to 3 (pp. 139 to 141), chart Fig. 6.")
PHL_OBS = "G. Haro and W. J. Luyten, three-image U, B, V plates of the Palomar 48-inch Schmidt; charts by E. Chavira"
add(id="B1", object="PHL 269", group="B", source=PHL_SRC, observers=PHL_OBS,
    claim="Table 1 ('Very definitely blue stars'), p. 139: PHL 269, 22 23.9 -08 36 (1950), mpg 19.0, B-V -0.2, U-B -0.3, Figs. 3 and 6.",
    prediction="An ultraviolet-excess object with no Gaia motion or parallax is a quasar: unresolved in Roman, F062-F213 not as blue as the hot stars (amendment 05:05-05:12 UTC).",
    roman_data="Program 1020, 7 filters F062 to F213 (2026-10-25), one exposure per filter.",
    measured="Fig. 6 tick (chart solved to 5.6 arcsec rms on 142 Gaia stars) is 2.4 arcsec from Gaia DR3 2621462460531787520 (G 18.94, BP-RP 0.74, motion consistent with zero). Roman F062-F213 = -0.08 AB, F158-F213 = -0.30 (25 control stars: -0.35 to -0.62); unresolved.",
    modern="Same position as SDSS J222634.26-082033.5, a quasar with 20 references in SIMBAD (redshift 1.336 there). SIMBAD and NED do not attach the name PHL 269 to it (name lookups, controls 3C 273 and PHL 1811 resolved, 2026-12-12).",
    verdict="PHL 269 is a quasar, not a blue star (identification through the 1992 chart).",
    known="The object is known (SDSS quasar); the cross-identification PHL 269 = SDSS J222634.26-082033.5 is not in SIMBAD or NED: new identification, not a new object.",
    evidence="phl/chart_fig6_solution.json; phl/PHL269_fig6_overlay.png; phl/phot.csv; sheets/B1_panel.png")
add(id="B2", object="PHL 284", group="B", source=PHL_SRC, observers=PHL_OBS,
    claim="Table 1, p. 139: PHL 284, 22 26.6 -09 04 (1950), mpg 18.9, B-V -0.2, U-B -0.2, Fig. 6.",
    prediction="A hot white dwarf: blue in every Roman colour, bluer than all control stars, unresolved.",
    roman_data="Program 1020, 7 filters F062 to F213, one exposure per filter.",
    measured="The only blue Gaia source near the Fig. 6 tick is Gaia DR3 2621218231511293952 (G 18.98, BP-RP -0.25, parallax 2.61 +/- 0.27 mas). Roman F062-F213 = -2.43 AB, bluest of all measured stars (controls -1.05 to +1.33); unresolved.",
    modern="SIMBAD: GALEX J222916.1-084843 = SDSS J222916.12-084845.1, type WD*, spectral type DA, 8 references; Gaia white-dwarf catalogue WD J222916.12-084845.12. The name PHL 284 is not attached to it.",
    verdict="PHL 284 is a hot white dwarf (claim confirmed; identification by chart and colour).",
    known="The white dwarf is known; the cross-identification with PHL 284 is new.",
    evidence="phl/PHL284_fig6_overlay.png; phl/phot.csv; sheets/B2_panel.png")
add(id="B3", object="PHL 5143", group="B", source=PHL_SRC, observers=PHL_OBS,
    claim="Table 3 ('Bluish or white stars'), p. 141: PHL 5143, 22 23.8 -08 33 (1950), mpg 17.2, U-V -0.3 (machine-readable row: -0.1), Fig. 3.",
    prediction="One object within about 1.5 arcmin bluer than nearly all field stars, near the catalogued magnitude.",
    roman_data="Program 1020, 7 filters.",
    measured="Chart Fig. 3 could not be solved. Candidate by colour and magnitude only: Gaia DR3 2621463869281083648 (G 17.05, BP-RP 0.33), 142 arcsec from the catalogue position; Roman F062-F213 = -1.39 (controls -0.79 to +0.39).",
    modern="SIMBAD: no other name at the candidate.",
    verdict="Not secured: a blue candidate exists, but 142 arcsec away and identified by colour only.",
    known="Nothing new claimed.",
    evidence="phl/phot.csv; phl/chart_fig3_solution.json (marked unreliable); sheets/B3_panel.png")
add(id="B4", object="PHL 5166", group="B", source=PHL_SRC, observers=PHL_OBS,
    claim="Table 3, p. 141: PHL 5166, 22 24.7 -08 48 (1950), mpg 18.1, U-V 0.0, Fig. 6.",
    prediction="If 'bluish or white', its Roman colours lie on the blue side of the control stars; Gaia colours say they do not.",
    roman_data="Program 1020, 7 filters.",
    measured="Fig. 6 tick star Gaia DR3 2621406149215742848 (G 17.31, BP-RP 0.80, 25.7 mas/yr), 1.7 arcsec from the tick. Roman F062-F213 = -0.61, inside the range of 5 control stars (-0.61 to +1.40) and equal to a G-type control.",
    modern="No blue Gaia source within 2 arcmin.",
    verdict="The star the 1992 chart marks is an ordinary star, not a blue one: the classification is not confirmed.",
    known="Nothing new claimed.",
    evidence="phl/PHL5166_fig6_overlay.png; phl/phot.csv; sheets/B4_panel.png")
add(id="B5", object="PHL 5209", group="B", source=PHL_SRC, observers=PHL_OBS,
    claim="Table 3, p. 141: PHL 5209, 22 26.4 -08 38 (1950), mpg 17.9, U-V 0.0, Fig. 6.",
    prediction="As B4; a hot white dwarf (G 19.39) 95 arcsec from the tick is measured as the alternative.",
    roman_data="Program 1020, 7 filters.",
    measured="Tick star Gaia DR3 2621425764331545344 (G 17.25, BP-RP 0.82): F062-F213 = -0.65, like the controls (-0.17 to +1.15). Alternative Gaia DR3 2621425283295200768 (G 19.39, BP-RP -0.37): F062-F213 = -2.33.",
    modern="The alternative is listed in SIMBAD as 'WD?' (Gaia white-dwarf candidate).",
    verdict="The charted star is not blue; the PHL object is either a misidentification on the chart or the fainter white-dwarf candidate 95 arcsec away (1.5 mag fainter than catalogued). Undecided.",
    known="Nothing new claimed.",
    evidence="phl/PHL5209_fig6_overlay.png; phl/phot.csv; sheets/B5_panel.png")

# ------------------------------------------------------------------ group C
C_PRED = ("Roman 2026 minus Gaia 2016.0 position equals 10.8 yr of the claimed motion; the first-epoch plate shows the star displaced "
          "backwards by the full amount. Verdict words and the 25 per cent threshold: shortlist.md, amendment 05:31 UTC.")
add(id="C1", object="LP 44-41", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row: 17 34 12 +73 39.0 (1950), pg 21.0, colour k, 0.07 arcsec/yr at 273 deg.",
    prediction="Rule in the header of 25_lp4441.py: a Pan-STARRS1 object within 4.5 arcmin displaced in Roman by 0.5 to 1.6 arcsec within 40 deg of PA 273, r fainter than 19; the reversed direction gives the chance rate.",
    roman_data="Program 1084 (2026-11), F158, up to 4 exposures; Pan-STARRS1 (2010 to 2014) through the MAST API.",
    measured="222 Roman sources, 363 PS1 objects, frame tie scatter 0.05 to 0.08 arcsec. Candidates in the claimed direction: 2; in the reversed direction: 2. The nearest candidate is a blend of two stars 1.0 arcsec apart.",
    modern="No Gaia star within 1 degree with the claimed motion and magnitude.",
    verdict="Not recovered (real against reversed control: 2 against 2).",
    known="Nothing new claimed.",
    evidence="luyten/lp4441_summary.txt; luyten/lp4441_candidate_zoom.png; luyten/lp4441_matches.csv")
for cid, nm, row in [("C2", "LP 44-55", "17 37 48 +73 32.0 (1950), pg 17.2, colour f, 0.10 arcsec/yr at 346 deg"),
                     ("C3", "LP 44-90", "17 44 12 +73 33.0 (1950), pg 17.5, colour f, 0.14 arcsec/yr at 142 deg"),
                     ("C6", "LP 757-555", "21 08 36 -11 50.0 (1950), pg 19.7, colour f-g, 0.05 arcsec/yr at 90 deg")]:
    add(id=cid, object=nm, group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS, claim="Catalogue row: " + row + ".", prediction=C_PRED,
        roman_data="Panel only (Roman cutout with Gaia sources marked).",
        measured="No Gaia DR3 star within 1 degree has a motion within 30 to 35 per cent of the claimed vector and a matching magnitude (Gaia TAP, 2026-12-12).",
        modern="Gaia DR3 cone searches by motion (5 arcmin, 1 degree).",
        verdict="Not recovered: no star with the claimed motion and magnitude.",
        known="Nothing new claimed.", evidence="queries/gaia_pmwide_%s.csv; sheets/%s_panel.png" % (cid, cid))
add(id="C4", object="LP 38-54", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row: 10 58 24 +71 50.0 (1950), pg 17.2, colour g-k, 0.12 arcsec/yr at 172 deg.", prediction=C_PRED,
    roman_data="Panel; plate measurement only.",
    measured="Most plausible star by magnitude and place, Gaia DR3 1073826177157734144 (G 16.94): POSS-I red 1953.28 to Gaia 2016.0 gives 33 +/- 7 mas/yr at 146 deg (Gaia 32.6). No Gaia star within 1 degree has the claimed motion.",
    modern="Gaia DR3.", verdict="Not recovered as catalogued: the plausible star moves at a quarter of the claim; identification uncertain.",
    known="Nothing new claimed.", evidence="luyten/dss_motion.csv; luyten/C4_LP38-54cand_dss.png; sheets/C4_panel.png")
add(id="C5", object="LP 41-509", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row: 15 18 06 +72 14.0 (1950), pg 16.4, colour a (white-dwarf suspect), 0.09 arcsec/yr at 292 deg.", prediction=C_PRED,
    roman_data="Programs with F129 and F146 coverage (panel).",
    measured="Gaia DR3 1696942338859735680 (G 17.15, BP-RP -0.09, parallax 7.90 mas, 37.2 mas/yr at 296), 75 arcsec from the 1950 place. POSS-I red 1953.45 to Gaia: 41 +/- 7 mas/yr at 287 deg.",
    modern="Known white dwarf WD J151812.55+720211.83; already listed in the Skydex entry roman-white-dwarf-infrared-excess-search.",
    verdict="Refined: the white-dwarf suspicion is right; the motion is 2.2 to 2.4 times smaller than Luyten's.",
    known="Repeat: the white dwarf is known (Gaia white-dwarf catalogue, Skydex). Only the link to Luyten's motion is ours.",
    evidence="luyten/dss_motion.csv; luyten/C5_LP41-509_dss.png; sheets/C5_panel.png")
add(id="C7", object="LP 42-46", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row: 15 16 54 +72 06.0 (1950), pg 19.4, colour k, 0.07 arcsec/yr at 117 deg.", prediction=C_PRED,
    roman_data="F129 panel.",
    measured="Gaia DR3 1696846269031294592 (G 17.17, 59 mas/yr at 116 deg, parallax 5.98 mas), 37 arcsec from the 1950 place. POSS-I red 1955.39 to Gaia: 63 +/- 5 mas/yr at 112 deg; difference from the claim 13 per cent.",
    modern="Gaia DR3: absolute magnitude and colour of an M dwarf.",
    verdict="Motion confirmed (identification by motion); the star is an M dwarf, not a white dwarf, and 2 mag brighter than catalogued.",
    known="Gaia motion already agrees; nothing new beyond the link.",
    evidence="luyten/dss_motion.csv; luyten/C7_LP42-46_dss.png; sheets/C7_panel.png")
add(id="C8", object="LP 182-39 = NLTT 47343", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row: 19 00 22 +47 40.9 (1950), pg 17.5, colour k, 0.257 arcsec/yr at 215 deg.", prediction=C_PRED,
    roman_data="Program 1087, one F146 exposure (2026-11-03, 28 s, detector 7), saturated core, 6 reference stars.",
    measured=("Roman 2026.839 minus Gaia DR3 2016.0 (two-parameter source 2131489950004199296, no Gaia motion): -1.489, -2.305 arcsec (east, north), "
              "i.e. 253.1 mas/yr at 212.9 deg (+/- 2 from the reference stars; saturated core and a single exposure: a systematic error of up to about "
              "10 mas/yr is not excluded). POSS-I red 1953.52 to Gaia: 253 +/- 7 at 211. Difference from the claim: 4 per cent. Latent-image check: the two "
              "preceding exposures on detector 7 are blank at that pixel."),
    modern="LSPM J1901+4745 (Lepine & Shara 2005): 254 mas/yr (-132, -217); UCAC4 (-132, -217); UCAC5 (-142, -227); NOMAD (-128, -212). VizieR, 2026-12-12.",
    verdict="Motion confirmed over 73 years (Luyten 1950s plates, POSS-I 1953, Gaia 2016, Roman 2026).",
    known="Repeat: the motion is already in LSPM-North and UCAC. New only as a Roman-epoch position for a star whose Gaia DR3 entry has no motion.",
    evidence="luyten/phot_c8.csv; luyten/roman_motion_C8.csv; luyten/dss_motion.csv; sheets/C8_panel.png")
add(id="C9", object="G 205-40 (control)", group="C", source="Giclas, H. L., Burnham, R. & Thomas, N. G. 1971, Lowell Proper Motion Survey, Northern Hemisphere (I/79 at CDS); catalogue row only.",
    observers="H. L. Giclas, R. Burnham Jr. and N. G. Thomas, Lowell 13-inch astrograph plate pairs",
    claim="Catalogue row: 0.58 arcsec/yr at 25 deg.", prediction=C_PRED + " Used as a control (known flare star and pair).",
    roman_data="Two exposures (duplicity test only).",
    measured="POSS-I red 1953.52 to Gaia (two-parameter source 2107011488274195840): 514 +/- 7 mas/yr at 25 deg; difference from the claim 11 per cent. The reference-star subtraction did not recover the known 0.5 arcsec companion.",
    modern="LSPM J1852+4538; SIMBAD 44 references; WDS CAC 16 (0.5 arcsec).",
    verdict="Control: motion recovered; the duplicity test failed on this known pair (no demonstrated power below 1 arcsec).",
    known="Known object.", evidence="luyten/dss_motion.csv; dup/C9_G205-40_stats.csv; sheets/C9_panel.png")
add(id="C10", object="LP 938-40 = NLTT 3034", group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS,
    claim="Catalogue row (NLTT): R 17.7, 0.205 arcsec/yr at 259 deg.", prediction=C_PRED,
    roman_data="Program 1089, 9 exposures (F062, F158, F184; 2026-11-05), detector 6, 4 reference stars.",
    measured=("The only star of that brightness at the place, Gaia DR3 5001565905265565696 (G 17.37), moves 42.8 +/- 0.6 mas/yr at 211.9 deg from Gaia 2016.0 to Roman 2026.846 "
              "(Gaia: 42.6 at 212; UKST blue 1976.89 to Gaia: 45 +/- 7 at 215). At the position Luyten's motion predicts there is nothing brighter than about AB 24. "
              "No Gaia star within 1 or 4 degrees has the claimed motion."),
    modern="PPMXL (-20, -37) for the same star; not in LSPM (southern) or rNLTT. VizieR, 2026-12-12.",
    verdict="Refuted as catalogued: the star at the NLTT position moves at a fifth of the claimed rate in a direction 47 deg away.",
    known="Gaia DR3 and PPMXL already contain the correct motion of this star, but no catalogue we checked records that NLTT 3034's motion is wrong.",
    evidence="luyten/phot_c10.csv; luyten/roman_motion_C10.csv; luyten/dss_motion.csv; luyten/C10_LP938-40_dss.png; queries/gaia_pmwide_C10.csv; queries/gaia_pmwide4_C10.csv; sheets/C10_panel.png")
for cid, nm, txt in [("C13", "LP 230-30 (control)", "244 +/- 9 mas/yr at 340 deg (claim 236 at 339)"),
                     ("C14", "LP 275-77 (control)", "272 +/- 6 at 253 (claim 265 at 254)"),
                     ("C15", "LP 229-36 (control)", "217 +/- 8 at 340 (claim 224 at 339)")]:
    add(id=cid, object=nm, group="C", source=LUYTEN_SRC, observers=LUYTEN_OBS, claim="Catalogue row: " + txt.split("(claim ")[1].rstrip(")") + ".",
        prediction="Control for the plate-to-Gaia method.", roman_data="none (plate method control)",
        measured="POSS-I red to Gaia DR3: " + txt + ".", modern="Gaia DR3 motion agrees.", verdict="Control recovered.", known="Known star.",
        evidence="luyten/dss_motion.csv; luyten/%s_*_control_dss.png" % cid)

# ------------------------------------------------------------------ group D
add(id="D1", object="MLB 861", group="D",
    source="Milburn, W. 1934, MNRAS 94, 255 (1934MNRAS..94..255M), 'Micrometrical Measures of Double Stars (25th Series)', table p. 257; read.",
    observers="W. Milburn, micrometer measures (2 nights, 1933.664)",
    claim="p. 257: '861 ... 19 17.6 [RA 1900] 39 20 [Dec] 114.1 [PA] 5.64 [Dist] 9.5 10.0 [Mags] 2 [Nights] .664 [1933+]'.",
    prediction="A Gaia pair within 1.5 degrees, both brighter than G 13.6, separation 4.6 to 6.7 arcsec, PA within 12 deg of 114 or 294 (amendment 05:31 UTC).",
    roman_data="Two F146 exposures (panel).",
    measured="One Gaia pair of that separation and angle within 1.5 degrees, 21.5 arcmin away, at G 13.3 and 13.5 (3.5 mag fainter than Milburn's 9.5 and 10.0).",
    modern="WDS flags the pair X (dubious).", verdict="Not found: no pair of those magnitudes, separation and angle near the printed place.",
    known="Agrees with the WDS 'dubious' flag; adds the Gaia search.", evidence="queries/viz_gaia_mlb861_1p5deg.tsv; papers/pages/1934MNRAS..94..255M_p03_row861.png; sheets/D1_panel.png")
add(id="D2", object="BRT 2223", group="D", source="Barton, S. G. (Astrographic Catalogue double stars, AJ lists 1926 to 1951); original not opened: WDS row only.",
    observers="S. G. Barton, from Astrographic Catalogue plates",
    claim="WDS row: 1928, 151 deg, 3.8 arcsec, 2 observations, mags 12.45 and 12.6.",
    prediction="Gaia two sources at 3.8 arcsec; Roman two stars.", roman_data="Program 1016, two F146 exposures, saturated core.",
    measured="Gaia DR3 2100044565984576768 single (G 12.13, RUWE 12.4, ipd_frac_multi_peak 67); no second star brighter than G 16 within 20 arcsec; Roman shows one star. Two pixel-level companion tests failed their own controls; the core-shape test was not run.",
    modern="VSX: ASAS J190330+3854.2 = KIC 3833859, eclipsing binary type EW, 0.4317 d.",
    verdict="Pair not seen as described; no companion established (the Gaia RUWE suggests an unresolved one).",
    known="Agrees with the WDS flag; the star is a known eclipsing binary.", evidence="dup/D2_BRT2223_stats.csv; dup/D2_BRT2223_*_resid.png; sheets/D2_panel.png")
add(id="D3", object="ALI 389", group="D", source="Ali, A. (Hyderabad astrographic zone, AJ 54, 199 and later lists); scans returned errors: WDS row only.",
    observers="A. Ali, Hyderabad astrographic plates",
    claim="WDS row: 1929, 61 deg, 10.3 arcsec, mags 12.2 and 12.8.", prediction="Gaia and Roman show the companion at 10.3 arcsec, PA 61.",
    roman_data="Two F146 exposures.", measured="Gaia DR3 2051022810003466752 (G 11.85); nearest neighbours G 16.65 at 11.6 arcsec PA 10 and G 17.34 at 17.4 arcsec PA 51; Roman shows the same.",
    modern="WDS flag X.", verdict="Not found as described: no star of magnitude about 12.8 at 10.3 arcsec, 61 deg.",
    known="Agrees with the WDS flag.", evidence="sheets/D3_panel.png; dup/D3_ALI389_stats.csv")
add(id="D4", object="ARA 1218", group="D", source="Aravamudan, S. (Nizamiah Observatory lists, 1963); not opened: WDS row only.",
    observers="S. Aravamudan, Nizamiah Observatory astrographic plates",
    claim="WDS row: 1919, 307 deg, 1.4 arcsec, mags 9.8 and 10.0.", prediction="Two saturated stars 1.4 arcsec apart in Roman.",
    roman_data="Three F106 exposures (saturated).", measured="Gaia DR3 6856972810562868352 single (G 8.93, RUWE 0.91); one set of diffraction spikes in Roman F106.",
    modern="WDS flag X.", verdict="Not seen: single in Gaia and in Roman (both stars of a 1.4 arcsec equal pair would give two spike sets).",
    known="Agrees with the WDS flag. Reported from the WDS row only, not as a tested old paper.", evidence="sheets/D4_panel.png")

# ------------------------------------------------------------------ group E (qualitative)
AM_SRC = "Arp, H. C. & Madore, B. F. 1987, A Catalogue of Southern Peculiar Galaxies and Associations (Cambridge Univ. Press); description field from CDS VII/170; catalogue row only."
AM_OBS = "H. C. Arp and B. F. Madore, by eye on SERC/ESO Schmidt survey films"
for cid, nm, desc, rd, seen, nedz in [
        ("E2", "AM 0053-374 = MCG-06-03-009", "I/A DBL. off MI.AX. of NGC 300", "F062, F158, F184 (2026-11-05)", "two bright cores about 4 arcsec apart inside one common envelope with an extension to the south-east, in all three filters", "NED: pair behind NGC 300, z = 0.055"),
        ("E3", "AM 0321-370 (near NGC 1316)", "CLOSE TRIPLE (HI.S.BR. GALAXIES)", "F062, F146, F158, F213 (2026-11-10)", "three separate galaxies within about 1.3 arcmin (an inclined spiral, a smaller spiral south-east of it, and a third galaxy 1 arcmin north); no bridge or tail at this stretch", "NED redshifts not compared here"),
        ("E4", "AM 0339-625 = ESO 83-9", "DBL. RING w. COMP'NS.", "F146 (2026-11-11)", "one galaxy with a ring-like loop and a long curved arm to the west, one companion 20 arcsec north-east; a second closed ring is not evident at this stretch", "NED"),
        ("E5", "AM 0437-621 = LEDA 127181", "DISTURBED GALAXY w. MATERIAL", "F146 (2026-11-11)", "a barred or lens-like disc galaxy; no clear tidal material outside the main body at this stretch (a satellite trail crosses the field)", "NED"),
        ("E6", "AM 2130-294 = MCG-05-50-017", "GALAXY w. PLUME + RING", "F062, F106, F158, F213 (2026-11-29)", "a bright galaxy with a long curved plume to the south and a loop or shell, seen in all four filters", "NED"),
        ("E7", "AM 0419-680 (LEDA 289285, LEDA 289116)", "CLOSE PAIR (#1), (#2)", "F146 (2026-11-11)", "an elliptical-like galaxy (#1) and a barred ring spiral (#2) about 64 arcsec apart; no bridge seen at this stretch", "NED: z = 0.0605 and 0.0592")]:
    add(id=cid, object=nm, group="E", source=AM_SRC, observers=AM_OBS, claim="Description: '%s'." % desc,
        prediction="Roman shows the morphology described (shortlist.md, group E); qualitative only, no surface-brightness limit measured.",
        roman_data=rd, measured="Seen by eye on the panel: " + seen + ".", modern=nedz,
        verdict="Qualitative only: " + ("consistent with the description" if cid in ("E2", "E3", "E6") else "partly consistent" if cid in ("E4", "E7") else "described material not seen at this stretch") + ".",
        known="All objects catalogued; no new claim.", evidence="sheets/%s_panel.png" % (cid if cid != "E7" else "E7a_panel.png; sheets/E7b"))

# ------------------------------------------------------------------ group F
NSV_SRC = "Oganesyan, E. Ya. 1978, Soobshch. Byurakan Obs. 50, 5 and 1982, 53, 77 (scans not opened); NSV Supplement rows (II/219); catalogue row only."
for cid, nm, row, star in [("F1", "NSV 20739", "16 40 50.4 +36 27 54, B 17.0, amplitude 1.4 mag, 'U-B = -0.6'", "blue star Gaia DR3 1328082266792111872 (G 17.21, BP-RP -0.25), 13.7 arcsec from the NSV place, and the star at the place"),
                           ("F2", "NSV 20746", "16 41 58.6 +36 21 52, B 17.6, amplitude 1.0 mag, 'U-B = -0.9'", "the star at the place (Gaia DR3 1328053469027445120) and a second star 1.1 arcsec away")]:
    add(id=cid, object=nm, group="F", source=NSV_SRC, observers="E. Ya. Oganesyan, Byurakan Schmidt plates", claim="NSV Supplement row: " + row + ".",
        prediction="A cataclysmic variable flickers within a date; a quasar is constant within a date; a constant star is constant throughout.",
        roman_data="720 and 728 F146 exposures on two dates 33 days apart (M13 time series).",
        measured="Light curves of the " + star + ": scatter 0.008 to 0.022 mag, equal to comparison stars of the same brightness; change between dates below 0.02 mag.",
        modern="Skydex roman-m13-periodic-variable-candidates lists both as searched and not flagged.",
        verdict="Claimed amplitude not seen: no variability above 0.02 mag on either date or between dates.",
        known="Mostly a repeat of the published M13 entry; adds the amplitude limit.", evidence="m13nsv/summary.csv; m13nsv/*.png; sheets/%s_panel.png" % cid)

# ------------------------------------------------------------------ group A from the three runs
def hodge_rows():
    f1 = os.path.join(W, "hodge/clouds.csv"); f2 = os.path.join(W, "hodge/allstar_clouds.csv"); f3 = os.path.join(W, "hodge/deep_clouds.csv")
    T1 = pd.read_csv(f1).set_index("id") if os.path.exists(f1) else pd.DataFrame()
    T2 = pd.read_csv(f2).set_index("id") if os.path.exists(f2) else pd.DataFrame()
    T3 = pd.read_csv(f3).set_index("id") if os.path.exists(f3) else None
    ids = sorted(set(T1.index) | set(T2.index) | (set(T3.index) if T3 is not None else set()), key=lambda s: int(s[1:]))
    out = []
    for cid in ids:
        src = T2 if cid in T2.index else (T3 if T3 is not None and cid in T3.index else T1)
        r = src.loc[cid]
        paper = r.paper; no = int(r["no"])
        bib = ("Hodge, P. W. 1972, PASP 84, 365 (1972PASP...84..365H), Table I p. 366; read." if paper == "H72"
               else "Hodge, P. 1988, PASP 100, 346 (1988PASP..100..346H), Table II p. 348; read.")
        size = ("%.1f x %.1f arcmin" % (r.a_arcmin, r.b_arcmin))
        v1 = T1.loc[cid, "verdict"] if cid in T1.index else "not run"
        v2 = T2.loc[cid, "verdict"] if cid in T2.index else "not run"
        if T3 is None:
            v3 = "third run pending"
        elif cid in T3.index:
            v3 = T3.loc[cid, "verdict"]
        else:
            v3 = "not in the photometry area"
        m3 = ""
        if T3 is not None and cid in T3.index and np.isfinite(T3.loc[cid, "excess_max"]):
            t = T3.loc[cid]
            m3 = ("Third run: max colour excess %.3f +/- %.3f mag (A_V about %.2f) at (%+.0f, %+.0f) arcsec, n = %d stars, control p = %.3f (95th pct of controls %.3f); "
                  "F087-F184 at the maximum %.3f (ratio %.2f, expected about 0.63); count ratio %.2f (p %.3f)." % (
                      t.excess_max, t.excess_err, t.A_V_equiv, t.dx_arcsec, t.dy_arcsec, t.n_in, t.p_control_max, t.ctrl_p95_max,
                      t.excess_C2_at_max, t.ratio_C2_C, t.count_ratio_at_max, t.p_count_ratio))
        final = v3 if T3 is not None else "pending"
        if final.startswith("confirmed"):
            fv = "Confirmed as extinction (third run)."
        elif final.startswith("reddening present"):
            fv = "Reddening present but smaller than Hodge's class implies (third run)."
        elif final.startswith("not confirmed"):
            fv = "Not confirmed as extinction at the third run's sensitivity."
        elif final.startswith("not testable"):
            fv = "Not testable (detector gap or too few stars)."
        else:
            fv = "Undecided: " + final + "."
        if T3 is not None and cid in T3.index and np.isfinite(T3.loc[cid, "excess_max"]) and final.startswith(("confirmed", "reddening")):
            t = T3.loc[cid]; off = float(np.hypot(t.dx_arcsec, t.dy_arcsec))
            if max(abs(t.dx_arcsec), abs(t.dy_arcsec)) >= 105:
                fv += " Caveat (annotation added after the run, not a rule change): the maximum is at the edge of the +/-120 arcsec scan, %.0f arcsec from the printed place, and may belong to neighbouring dust." % off
            if t.excess_max / t.excess_err < 3:
                fv += " Caveat (annotation added after the run): the excess is only %.1f times its bootstrap error (%d stars)." % (t.excess_max / t.excess_err, t.n_in)
        if v1 != "not run" and v2 != "not run" and T3 is not None and cid in T3.index and len({("reddening" if v.startswith("reddening") else v[:12]) for v in (v1, v2, v3)}) > 1:
            fv += " The three runs disagree (first: %s; second: %s; third: %s)." % (v1, v2, v3)
        out.append(dict(id=cid, object="Hodge %s No. %d" % ("1972" if paper == "H72" else "1988", no), group="A", source=bib,
                        observers="P. W. Hodge, by eye on Curtis and ADH Schmidt plates (1972) and CTIO 4-m plates (1988)",
                        claim="Dark nebula at %s %s (1975), size %s, Lynds class %s%s." % (r.ra1975, r.dec1975, size, r.lynds if isinstance(r.lynds, str) else "none given",
                                                                                         (", Hodge 'density' %s" % r.h72_density) if paper == "H72" and pd.notna(r.h72_density) else ""),
                        prediction="Colour excess of at least 0.3 mag (class 3 to 5) or 0.08 mag (class 1, 2 or none) in F062-F158 within 2 arcmin, control probability at most 0.05.",
                        roman_data="Program 1006 eight-band LMC table (read-only copy from work/lmcvar/colors.parquet).",
                        measured=(m3 or "Third run: no measurement.") + " First run: %s. Second run: %s." % (v1, v2),
                        modern="No later paper tests individual clouds (SIMBAD: no later reference for 26 of 28); OGLE-IV and VMC maps exist at arcminute resolution (not compared).",
                        verdict=fv, known="Not tested before at this resolution as far as checked; Hodge's clouds are catalogued.",
                        evidence="hodge/clouds.csv; hodge/allstar_clouds.csv; hodge/deep_clouds.csv; hodge/deep_summary.txt"))
    return out


R = hodge_rows() + R
V = pd.DataFrame(R)
V.to_csv(os.path.join(W, "verdicts.csv"), index=False)
os.makedirs(S, exist_ok=True)
for r in V.itertuples():
    pan = [p for p in (r.evidence.split("; ")) if p.endswith("_panel.png")]
    txt = ["# %s: %s" % (r.id, r.object), "",
           "Group %s. Sheet written by code/oldpapers/30_verdicts.py from the files listed under Evidence (paths relative to work/oldpapers/)." % r.group, "",
           "## Old source", r.source, "", "Original observers: " + r.observers, "",
           "## Claim", r.claim, "", "## Prediction (fixed before the Roman cutout was opened; rules in shortlist.md)", r.prediction, "",
           "## Data", r.roman_data, "", "## Measured", r.measured, "", "## Modern catalogues", r.modern, "",
           "## Verdict", r.verdict, "", "## Already known?", r.known, "", "## Evidence", r.evidence, ""]
    if pan:
        txt += ["![panel](%s)" % os.path.basename(pan[0]), ""]
    open(os.path.join(S, "%s_sheet.md" % r.id), "w").write("\n".join(txt))
with open(os.path.join(W, "verdicts_summary.txt"), "w") as f:
    for g, gg in V.groupby("group"):
        f.write("Group %s (%d objects)\n" % (g, len(gg)))
        for r in gg.itertuples():
            f.write("  %-4s %-40s %s\n" % (r.id, r.object[:40], r.verdict))
        f.write("\n")
print(open(os.path.join(W, "verdicts_summary.txt")).read())
