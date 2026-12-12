#!/bin/sh
# Command sequence for the vetting of thirteen changing sources of the PFAC field (Roman programs 1084, 1088, 1033, 1028).
# Run from the project root. Every job was run with: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1. The steps were run one by one on 2026-12-12 (UT); the sequence has not been
# re-executed end to end from a clean copy.
set -e
PY=.venv/bin/python; T=code/transients2; W=work/transients2/p1084_b; CUTS=work/transients2/CUTS_v2_2026-12-11.json
# 0. search of the field and screening of its strongest-tier positions (shared with the entries for P1084_T57 and P1084_T60)
$PY $T/03_fetch_catalogs.py 1084; $PY $T/03_fetch_catalogs.py 1088; $PY $T/03_fetch_catalogs.py 1033
$PY $T/04b_gaia.py pfac1084
$PY $T/05_search.py pfac1084 $CUTS v2 --blind; $PY $T/07_post.py pfac1084 v2; $PY $T/07b_amend.py pfac1084 v2; $PY $T/10_list.py pfac1084 v2
# forced photometry of the tier-1 list in F158 and F184, two exposures per date (tags vet_p1084_0, vet_p1084_1, vet_p1084_2)
$PY $T/19_multiepoch_verdict.py work/transients2/summary/vet_p1084_multiepoch.csv work/transients2/pfac1084/v2/cand_tier1.csv vet_p1084_0 vet_p1084_1 vet_p1084_2
$PY $T/20_roll_check.py work/transients2/summary/vet_p1084_flagged.csv pfac1084 work/transients2/summary/vet_p1084_roll.csv vet_p1084_0 vet_p1084_1 vet_p1084_2
# 1. the thirteen positions (cands.csv); tests written to TESTS_2026-12-12.txt before step 2 was started
$PY $T/cls_lightcurve.py $W/cands.csv p1084_b --cap 6 --threads 3 --filters f087,f106,f129,f146    # up to six exposures per date
$PY $T/p1084b_table.py                               # one table per object: every date and filter, reference level, change
$PY $T/p1084b_spikes.py                              # diffraction-spike directions measured on a G 8.2 star at three roll angles
$PY $T/p1084b_tests.py                               # R1 detector positions, R2 roll blocks and spikes, R4 centroid of the varying light, R5
$PY $T/p1084b_ring.py                                # ring test (amendment AM2)
$PY $T/p1084b_persist.py                             # R3: bright stars at the source's pixels in the preceding exposures
$PY $T/p1084b_host.py                                # Roman catalogue rows at and around each position
$PY $T/p1084b_fig.py                                 # reference / change / difference sheets
# 2. checks (anonymous public queries with controls; times are in the output files)
$PY $T/p1084b_checks.py                              # Fink copy of the Transient Name Server, Skydex index, ZTF and Rubin alert cones, Legacy Surveys
$PY code/archives/coverage.py --csv $W/pos_utc.csv --out $W/archives --threads 2 --only irsa_euclid_cat,euclid_esa,ned,simbad,datalab_tap,mast_ps1,fink_ztf,fink_lsst,antares,gaia,chandra_csc,irsa_wise_2mass
$PY $T/p1084b_hostz.py                               # SDSS DR16, Legacy Surveys photometric redshifts, DESI DR1, Milky Way reddening
$PY $T/spec_coverage.py $W/pos_date.csv $W/spec_coverage.csv --window 30   # prism and grism exposures covering each position (listed only)
# 3. class fits under the fixed rules, verdicts, entry
$PY $T/p1084b_classprep.py
$PY $T/cls_classify.py $W/objects.csv --out $W/fits
$PY $T/p1084b_verdict.py
$PY $T/p1084b_entry.py
