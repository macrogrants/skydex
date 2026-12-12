#!/bin/sh
# Task 7 (classification): commands in the order they were run on 2026-12-11.  Not re-executed end to end.
# Environment: nice -n 19 ionice -c3, OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1, at most 2 workers.
PY=.venv/bin/python; C=code/transients2; W=work/transients2/cls
# --- light curves (reusable): <cands.csv with id,ra,dec> <tag>  ->  $W/<tag>/lc_<id>.csv, forced.csv, hosts via cls_host.py
$PY $C/cls_cover.py --selftest
$PY $C/cls_lightcurve.py $W/cands_T03.csv T03 --cap 4 --threads 1 --stage plan,fetch,measure
$PY $C/cls_lightcurve.py $W/cands_rapid1062.csv rapid1062 --cap 2 --threads 1 --stage plan,fetch,measure
$PY $C/cls_cover.py work/transients2/known/known_transients.csv $W/plan_known_all.csv     # then copied to $W/known/plan_all.csv
$PY $C/cls_lightcurve.py $W/cands_known.csv known --cap 2 --threads 1 --stage plan,fetch,measure
# --- hosts and redshifts
$PY $C/cls_host.py T03; $PY $C/cls_host.py rapid1062; $PY $C/cls_host.py known
$PY code/archives/coverage.py --csv $W/hostq/positions.csv --out $W/hostq --only irsa_euclid_cat,ned,simbad,vizier --threads 1
$PY code/archives/coverage.py --csv $W/hostq2/positions.csv --out $W/hostq2 --only irsa_euclid_cat,ned,simbad --threads 1
$PY $C/cls_redshift.py $W/hostq/positions_all.csv $W/hostq/datalab_z.csv 6
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10      # control, must return AT 2026amvp
$PY $C/cls_hostz.py $W/hostz.csv T03 rapid1062 known
$PY $C/cls_rapid.py rapid1062 $W/rapid1062_photometry.csv
# --- T03 checks that do not involve fitting
$PY $C/cls_t03_ring.py
# --- rules, simulations (before any T03 fit), fits
$PY $C/cls_fit.py --spacing-test
$PY $C/cls_sim.py A 5 1 $W/sim_A.csv      # stopped after 13 objects; kept as sim_A_before_optimiser_fix.csv
$PY $C/cls_sim.py C 4 7 $W/sim_C.csv
$PY $C/cls_sim_summary.py $W/sim_C.csv
$PY $C/cls_classify.py $W/objects_T03.csv --out $W/fits_T03
$PY $C/cls_t03.py
$PY $C/cls_objects.py $W/objects.csv rapid1062 known
$PY $C/cls_classify.py $W/objects.csv --out $W/fits
$PY $C/cls_validate.py known
$PY $C/cls_table.py $W/objects_all.csv
# --- added after 16:17 (amendments 3-5): third T03 run, controls, new candidates, tables
$PY $C/cls_sim.py C 4 7 $W/sim_C.csv; $PY $C/cls_sim_summary.py $W/sim_C.csv      # re-run with the pre-explosion fix
$PY $C/cls_classify.py $W/objects_T03.csv --out $W/fits_T03; $PY $C/cls_t03.py; $PY $C/cls_t03_followup.py
$PY $C/cls_classify.py $W/objects_P01old.csv --out $W/fits_test; $PY $C/cls_classify.py $W/objects_amvp_variant.csv --out $W/fits_test; $PY $C/cls_classify.py $W/objects_HE_variant.csv --out $W/fits_test
# new candidates: light curves built by the coordinator with cls_lightcurve.py in $W/vet4, $W/vet_h1062, $W/tnsctl
$PY $C/cls_host.py vet4 C1020_T14,S1009_F01,C1020_T16; $PY $C/cls_host.py vet_h1062 H1062_F18; $PY $C/cls_host.py tnsctl AT2026akgk,AT2026ajoc
$PY code/archives/coverage.py --csv $W/hostq3/positions.csv --out $W/hostq3 --only irsa_euclid_cat,ned,simbad --threads 1
$PY $C/cls_redshift.py $W/hostq3/positions.csv $W/hostq3/datalab_z.csv 6        # Data Lab was down: recorded as not checked
$PY $C/cls_hostz.py $W/hostz.csv T03 rapid1062 known vet4 vet_h1062 tnsctl
$PY $C/cls_objects.py $W/objects_new.csv vet4 vet_h1062 tnsctl --cands=$W/cands_new.csv   # then G1089_T01 row and the AT 2026ajoc redshift added by hand (see objects_new.csv)
$PY $C/cls_classify.py $W/objects_new.csv --out $W/fits_new
$PY $C/cls_objects_all.py; $PY $C/cls_table.py $W/objects_all.csv --fits $W/fits_new,$W/fits_T03,$W/fits,$W/fits_test
# For further candidates: cls_lightcurve.py <cands.csv> <tag>; cls_host.py <tag>; coverage.py + cls_redshift.py on the positions;
# cls_hostz.py $W/hostz.csv <all tags>; cls_objects.py <objects.csv> <tag> --cands=<cands.csv with id,ra,dec,prog,status,note,mwebv>; cls_classify.py; cls_table.py
