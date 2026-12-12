#!/bin/bash
# White dwarfs with an infrared excess in the Roman commissioning release: commands in the order they were run.
# Run from the project root. Every job single-threaded, niced. Rules: work/wd/RULES_preregistered_2026-12-11.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python"
$PY code/wd/01_geometry.py r0102001002001007001_0001 f213   # detector layout from one exposure, tested on another
$PY code/wd/02_fields.py                                     # first look at the visit index (superseded by 04/06 for the cones)
$PY code/wd/03_expindex.py                                   # exposure list from the bucket key listing
$PY code/wd/04_pointings.py                                  # exact pointing of all 12,830 imaging exposures (header range requests)
$PY code/wd/05_models.py                                     # Koester DA spectra and filter curves (SVO)
$PY code/wd/05b_starmodels.py                                # Kurucz spectra for the field-star colour terms
$PY code/wd/07_modelgrid.py                                  # synthetic photometry grid
for k in 0 1 2; do $PY code/wd/06_wdcat.py $k 3 & done; wait # Gentile Fusillo et al. 2021 around every pointing (CfA VizieR mirror)
$PY code/wd/06_wdcat.py                                      # merge
$PY code/wd/08_plan.py                                       # which white dwarf on which detector of which exposure
$PY code/wd/10_known.py                                      # SIMBAD WD* list, published IR-excess and WD+MS lists (CfA mirrors)
$PY code/wd/10b_known_match.py                               # which of them are in the sample (controls N1)
$PY code/wd/10c_known_excess.py                              # published excess flags of sample objects
$PY code/wd/08b_plan_extra.py                                # rule S2 additions: SIMBAD WD* without a catalogue row (amendment A4)
# L4 catalogues -> extraction shards. Arguments: worker k of n, exposure caps (amendments A3, A5). Up to 10 connections to the Roman bucket.
for k in 0 1 2 3 4 5; do $PY code/wd/09_fetch.py $k 6 16 1 & done; wait      # stopped by hand inside program 1087 (amendment A8): 2222 of its 4009 catalogues are on disk
$PY code/wd/09_fetch.py 0 1 16 1 plan_extra_sel.parquet      # the rule S2 additions
$PY code/wd/18_area.py                                       # area and number of white dwarfs per program and filter
for s in tmass gaia vhs; do $PY code/wd/11_refcats.py $s & done; wait   # 2MASS (IRSA), Gaia DR3 (ESA), VHS (ESO) field stars; one process per service
$PY code/wd/11_refcats.py merge
$PY code/wd/12_calib.py                                      # flag bits, bright limits, per-catalogue zero points (ordinary stars only)
$PY code/wd/13_phot.py                                       # match, per-exposure and per-filter white dwarf photometry, neighbours, densities, catalogue cuts (A7-A9)
$PY code/wd/14_excess.py --blind                             # calibration, controls, deficit-side tail only
for k in 0 1 2 3 4 5 6 7; do $PY code/wd/15_inject.py $k 8 & done; wait   # injections (before unblinding)
$PY code/wd/15_inject.py merge                               # per-object limits
$PY code/wd/14_excess.py                                     # unblinded
$PY code/wd/16_resolved.py                                   # resolved neighbours
$PY code/wd/19_locus.py                                      # model-free colour locus (rule M3)
# After unblinding, for the flagged objects (iwd numbers of candidates.csv; these were run one object at a time):
for i in 949 1400 3230 4699 100015 1309 874 4645 4917 1428 100001 1303 1150; do $PY code/wd/17_cutouts.py $i; done    # cutouts from the L2 images (range requests)
for i in 3230 1400 4699 100015 949 1428 874 4645 4917 1309 100001; do $PY code/wd/20_dossier.py $i; done               # 2MASS, AllWISE, CatWISE (IRSA), VHS (ESO), SIMBAD within 30 arcsec
$PY code/wd/21_followup.py 3230 1400 4699 100015 949 1428 874 4645 4917 1309 100001   # centroid shifts, locus z, archival photometry per flagged object
for i in 3230 1400 4699; do $PY code/wd/22_literature.py $i; done   # SIMBAD bibliography; the VizieR table cones saved under work/wd/literature/ were made with the same request form
$PY code/wd/23_twocomp.py 3230:17748:7.576 1400:32281:7.40 4699 1309 100015   # white dwarf (published Teff and log g where given) plus a second source
$PY code/wd/24_summary.py                                    # counts quoted in the entry
$PY code/wd/25_skydex_draft.py                               # tables, cutouts, plot series of the draft entry
$PY code/wd/26_make_entry.py                                 # the entry text, numbers formatted from the result files
