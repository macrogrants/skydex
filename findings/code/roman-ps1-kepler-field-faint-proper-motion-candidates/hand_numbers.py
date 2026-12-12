# Numbers copied from the text outputs of the final run (work/pm/kepler1087, all 314 PS1 cones; pipeline finished 2026-12-12 06:36 UTC,
# post chain 09:56 UTC). File named beside each group. Executed by entry_text.py.
HAND.update(
    # plan.txt, depth.txt, first_stats.txt, combine.txt
    area1="145.5", area2="98.7", n_ps1="17,054,520", base_lo="13.6", base_hi="15.3", base_med="14.7", depth5="25.2", tie_n="365", tie_rms="5.2", n_first_matched="11,205,030",
    # select.txt
    n_gaia_clean="3,459,192", floor_bright="0.45", floor_mid="1.5", floor_t1="2.2", floor_t2="4.2", floor_t3="7.9", n_clean_targets="1,953,075", n_nogaia="1,685,514", n_2p="267,561",
    rec_all="45,816", rec_clean="27,250", rec_ok="25,483", rec_frac="0.94", rec_slopeE="0.997", rec_slopeN="0.999", rec_scatE="0.76", rec_scatN="0.78",
    fm_n="185", fm_all="367,981", fm_rate="5.0e-4", ext_all="368,229", ext_n="5,048", chance_rate="7.6e-3", chance_orph="22,745", chance_exp="187",
    inj_n="896,784", inj_20="0.49", inj_30="0.82", inj_40="0.94", inj_55="0.90", inj_40_b="1.00", inj_40_f="0.85", clean_frac="0.40", unclean_pct="60",
    surv="27,180", surv_single="11,043", t1_avail="4,744", t1_pass="3,447",
    # uhs.txt
    t2_avail="23,188", t2_pass="14,851", t2_gaia_pass="0.915", t2_gaia_n="53,373", t2_false45="3.0e-5", t2_wrong_pass="87", t2_wrong_n="1,435",
    # products/final.txt
    pr_20="0.74", pr_50="0.13", n_two_only="3,795", n_single="6,132", n_rej="8,510",
    # band_controls.txt
    band_fail="23", band_n="775", band_ctl_movers="3 of 300", band_ctl_false="111 of 124", band_ctl_rej="291 of 291",
    # fast.txt
    fast_pairs="1,318", fast_ctl="461", fast_track="92", fast_ctl_track="1", fast_ctl_all="921", fast_gaia="359 of 631", inj_fast="0.77 to 0.83",
    # latent.txt
    lat_det="1,809", lat_hits="1", lat_chance="5 of 1,805",
    lat_note=("The one flagged detection belongs to Roman J191114.54+383556.7, whose other detection is clear, so the object stays and is marked in the table. "
              "Positive control: in this program a Gaia star of G 9 to 11 is followed by a catalogued source at the same pixel in the next exposure in 9.2% of cases, against 2.2% at positions 60 pixels away, so latent images do occur here and the test can see them."),
    # simbad_field.txt
    simbad_field=("A SIMBAD query of the whole field (Harvard mirror, 2026-12-12 09:51 UTC) returned 10,374 objects of the white-dwarf, brown-dwarf and low-mass-star classes or with catalogued motions of 60 mas/yr or more. "
                  "Positive control: of 174 clean stars with a Gaia motion and a SIMBAD motion of 20 to 67 mas/yr, 169 are selected by the two-epoch cut, all 169 within max(5 mas/yr, 20%) of the SIMBAD value. "
                  "17 SIMBAD objects coincide with target-class objects (no Gaia motion); none is selected, and none is in the list: their measured motions are below the threshold or disagree with the catalogued ones, "
                  "and two of them (G 205-55 and LSPM J1922+4605, catalogued at 607 and 559 mas/yr) move faster than the 300 mas/yr limit of the fast channel (`simbad_field.txt`)."),
    wd_cost=("of 2,380 SIMBAD white dwarfs (WD* and WD?) on the footprint that have a Gaia motion and a Roman counterpart, 1,158 pass every cleaning rule except the window, and only 345 of those (30%) pass the window; "
             "for g - i below -0.3 the fraction is 117 of 707. For these known white dwarfs F146 minus the reddest Pan-STARRS1 band has a median of 0.95 mag (5 to 95%: 0.38 to 1.48), while the window ends at +0.8. "
             "**The search is therefore blind to most white dwarfs hotter than about 10,000 K.** The window was fixed before targets were seen (rule A11b) to keep chance matches out, and widening it after the results would add objects, which the rules forbid (amendment A11h)."),
    # cpm_pairs.txt
    cpm_text=("Common-proper-motion pairs (2 to 20 arcsec apart, consistent motions) among the 8,812 confirmed objects and 49,430 Gaia stars above 20 mas/yr: 143, against a mean of 80.5 when the companion list is displaced by 2 and 4 arcmin "
              "(an excess of about 62 over chance); 14 pairs are 2 to 5 arcsec apart. The closest pair of white-dwarf candidates is Roman J190116.26+381809.4 and J190116.41+381812.0, 3.1 arcsec apart, "
              "with motions of 69.0 and 67.4 mas/yr in nearly the same direction (`cpm_pairs.csv`). The pair list is descriptive and selects nothing."),
    # judgement from the controls (select.txt, uhs.txt, latent.txt)
    false_exp=("below one object from chance pairs (187 chance survivors expected at the two-epoch stage, times a UHS false-pass rate of at most 6e-4 measured on static stars given false motions of 20 mas/yr) and below one from "
               "Pan-STARRS1 mean-position errors (about 980 static objects expected above the threshold, times the same rate); none from latent images (test above). The larger risk is a wrong motion for a real mover: "
               "among Gaia movers whose two-epoch motion is wrong by more than 30%, 87 of 1,435 still pass the UHS test."),
    gap_pct="32",
    wd_kilic=("Of the 163 objects with either white-dwarf label, 60 also lie below the white-dwarf line of Kilic et al. (2006) in H_g against g - i, 16 lie above it and 87 lack a g magnitude."),
    ucd_d="120 to 2,600 (median 280)",
)
KNOWN_SOURCES = [
    "SIMBAD (Harvard mirror), 2026-12-12 09:56 UTC: 3-arcsec cone around each of the 804 at its position for the catalogue epoch (control KIC 8462852 returned its rows): 3 objects within 3 arcsec, 2 with a motion",
    "SIMBAD field query (Harvard mirror, 10 box queries, 2026-12-12 09:51 UTC): 10,374 objects of the target classes; the recoveries are described under Evidence",
    "Gaia DR3 (IRSA, 314 cones fetched for the tie): none of the 804 has a proper motion; the Gaia status of each object is in the table",
    "CatWISE2020 (IRSA, cones reused from the second pass and 34 new; control returned a row): 620 have a source within 3 arcsec, 130 with a motion of 3 sigma or more",
    "GPS1 (VizieR, CfA mirror; control returned a row): 6 within 2 arcsec",
    "PPMXL, USNO-B1.0 and the Kepler Input Catalog (VizieR, CfA mirror; each control returned a row): 39, 14 and 14 with a non-zero motion within 3 arcsec",
    "Montreal White Dwarf Database (table file, 163,231 rows, 1,343 in the field box; control: 976 of 1,351 entries in the box have a Gaia DR3 source within 2 arcsec): none of the 804 within 5 arcsec",
    "Skydex position index (commit aa97817, 546 findings, refreshed 2026-12-12 09:35 UTC), 10-arcsec radius: 2 of the 804 lie 8.1 and 9.5 arcsec from rows of the table objects_not_searched.csv of roman-white-dwarf-infrared-excess-search, a list of stars that entry did not search; at 8 to 10 arcsec, more than twice the largest displacement of any listed object since 2012, they are different stars, and no entry is about these objects",
    "NOT CHECKED: the Pan-STARRS1 3-pi proper-motion catalogue (no reachable query path); Legacy Surveys DR10 north (does not cover most of the field); SIMBAD at CDS and VizieR at CDS (tapvizier) returned error pages and the Harvard and CfA mirrors were used instead; the Transient Name Server (refuses scripted requests; not relevant to stars with decade-long detection histories); literature not indexed by these services",
]
