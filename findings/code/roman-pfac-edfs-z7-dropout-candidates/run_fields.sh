#!/bin/sh
# Pixel photometry, selection and vetting, field by field, in the order run (see run_all.sh for what comes before).
# Each line was started under  nice -n 19 ionice -c3  with the load gate (code/highz/when_free.sh); at most 10 connections to the bucket.
PY=.venv/bin/python
P=work/highz/presel

# ---- program 1084 (PFAC field), class F087 only -------------------------------------------------------------------------------
# pass 1: the single F087 coadd of each cell, at every stage-A position of the first list (94453 positions; the later, shorter
# stage-A lists are subsets of it); identifiers were then remapped to the stable cell+pixel form (tag p1_1084)
$PY code/highz/06_forced.py $P/1084_real_f087.csv p1_1084_real 0 3 --nthr 2 --filters col:p1 --blank    # and parts 1 3, 2 3
$PY code/highz/05c_quadcov.py 1084 real            # four-sided coverage and 0.6 arcsec blue-neighbour veto -> 1084_real_q.csv
$PY code/highz/06b_stack.py p1_1084 p1_1084
$PY code/highz/08a_pass1.py p1_1084 $P/1084_real_q_f087.csv $P/1084_real_pass2.csv
$PY code/highz/06_forced.py $P/1084_real_pass2.csv p2_1084 --nthr 5 --filters col:p2 --blank
$PY code/highz/06b_stack.py all_1084 p1_1084 p2_1084
$PY code/highz/08_select.py all_1084 $P/1084_real_pass2.csv real_1084
# controls: random 1200 of the F087 class of each control list
for m in reversed scrambled; do
  $PY code/highz/05c_quadcov.py 1084 $m
  $PY code/highz/06_forced.py $P/1084_${m}_q_f087_sample.csv p1_1084_$m --nthr 2 --filters col:p1 --blank
  $PY code/highz/06b_stack.py p1_1084_$m p1_1084_$m
  $PY code/highz/08a_pass1.py p1_1084_$m $P/1084_${m}_q_f087_sample.csv $P/1084_${m}_pass2.csv
  $PY code/highz/06_forced.py $P/1084_${m}_pass2.csv p2_1084_$m --nthr 2 --filters col:p2 --blank
  $PY code/highz/06b_stack.py all_1084_$m p1_1084_$m p2_1084_$m
  $PY code/highz/08_select.py all_1084_$m $P/1084_${m}_pass2.csv ${m}_1084
done

# ---- program 1062 (Euclid Deep Field South), classes F087, F106, F129 ---------------------------------------------------------
$PY code/highz/12_euclid.py 1062                    # Euclid Q1 MER catalogue per cell (IRSA TAP)
for m in real reversed scrambled; do $PY code/highz/05c_quadcov.py 1062 $m; done
$PY code/highz/12b_euclid_match.py $P/1062_real_q.csv $P/1062_real_q_euclid.csv        # optical veto (VIS S/N >= 3)
# pass 1a: drop filter only (lists split into sources with / without a Euclid counterpart; column pD = drop filter)
$PY code/highz/06_forced.py $P/1062_p1a_matched.csv p1a_1062_m 0 2 --nthr 3 --filters col:pD --blank     # and part 1 2
$PY code/highz/06_forced.py $P/1062_p1a_unmatched.csv p1a_1062_u 0 2 --nthr 3 --filters col:pD --blank   # and part 1 2
$PY code/highz/06b_stack.py p1a_1062 p1a_1062_m p1a_1062_u
$PY code/highz/08a_pass1.py p1a_1062 $P/1062_real_q_euclid.csv $P/1062_real_pass2.csv drop
$PY code/highz/06_forced.py $P/1062_real_pass2.csv p2_1062 --nthr 5 --filters col:p2 --blank
$PY code/highz/06b_stack.py all_1062 p1a_1062_m p1a_1062_u p2_1062
$PY code/highz/08_select.py all_1062 $P/1062_real_pass2.csv real_1062
# controls: random 500 of each control list (all classes), no Euclid veto
for m in reversed scrambled; do
  $PY code/highz/06_forced.py $P/1062_${m}_q_sample.csv p1a_1062_$m --nthr 3 --filters col:pD --blank
  $PY code/highz/06b_stack.py p1a_1062_$m p1a_1062_$m
  $PY code/highz/08a_pass1.py p1a_1062_$m $P/1062_${m}_q_sample.csv $P/1062_${m}_pass2.csv pD
  $PY code/highz/06_forced.py $P/1062_${m}_pass2.csv p2_1062_$m --nthr 3 --filters col:p2 --blank
  $PY code/highz/06b_stack.py all_1062_$m p1a_1062_$m p2_1062_$m
  $PY code/highz/08_select.py all_1062_$m $P/1062_${m}_pass2.csv ${m}_1062
done

# ---- program 1049 (COSMOS): known objects only ------------------------------------------------------------------------------
$PY code/highz/06_forced.py work/highz/known/known_positions.csv known --nthr 5 --blank
$PY code/highz/06b_stack.py known known
$PY code/highz/07c_known_recovery.py

# ---- remainder of the reversed control lists (everything not in the first samples; label reversedB), same chain ---------------
#   lists: $P/1084_reversedB_q_f087_sample.csv (4144), $P/1062_reversedB_q_sample.csv (1558); commands as in the loops above with m=reversedB

# ---- vetting -------------------------------------------------------------------------------------------------------------------
$PY code/highz/16_vet.py real_1084 $P/1084_real_pass2.csv p1_1084,p2_1084             # sources passing B1-B3: shape, visit record, duplicates
$PY code/highz/16_vet.py real_1062 $P/1062_real_pass2.csv p1a_1062_m,p1a_1062_u,p2_1062
$PY code/highz/13_photoz.py work/highz/sel/real_1084_survivors.csv work/highz/photoz/real_1084
$PY code/highz/13_photoz.py work/highz/sel/real_1062_survivors.csv work/highz/photoz/real_1062
$PY code/highz/10_sheets.py work/highz/sel/vet_pass.csv 6                             # cutouts in every filter of the 20 sources passing B1-B5
#   the cutouts were inspected; verdicts in work/highz/sel/visual_inspection.csv; sources not on spikes -> work/highz/sel/vet_l2.csv
$PY code/highz/09_l2check.py work/highz/sel/vet_l2.csv work/highz/sel/l2 f106,f129,f158,f184 p1_1084,p2_1084,p1a_1062_m,p1a_1062_u,p2_1062
$PY code/highz/06_forced.py work/highz/sel/stars_ref.csv stars --nthr 6 --filters f106,f129,f158,f184     # comparison stars in the same cells
$PY code/highz/06b_stack.py stars stars
$PY code/highz/18_concentration.py                                                    # resolved or point-like
$PY code/highz/13_photoz.py work/highz/sel/final_input.csv work/highz/photoz/final    # vetted sources, with the measured sizes
$PY code/highz/20_euclid_dr1.py                                                       # Euclid DR1 deep catalogue at the EDFS sources
$PY code/highz/17_novelty.py work/highz/sel/novelty_list.csv work/highz/sel/cand      # SIMBAD, NED, VizieR with controls
$PY code/skydex/build_index.py                                                        # project tool: Skydex index
sh code/highz/23_skydex_tns.sh                                                        # Skydex index (30 arcsec) and TNS mirror (10 arcsec) cones with the TNS control
$PY code/highz/22_fluxscale.py                                                        # flux scale against Euclid Q1
$PY code/highz/10_sheets.py work/highz/sel/vet_extra.csv 1                            # two saturated stars and the reversed-control passes
$PY code/highz/10_sheets.py work/highz/sel/vet_extra2.csv 1                           # reversed-control passes of the remainder lists

# ---- completeness, expected numbers, controls, final tables, draft -----------------------------------------------------------------
$PY code/highz/15_completeness.py 1084 all_1084 f087 real_1084
$PY code/highz/15_completeness.py 1062 all_1062 f087,f106,f129 real_1062
$PY code/highz/11_expected.py work/highz/sel/completeness_real_1084.csv 0.4038 real_1084
$PY code/highz/11_expected.py work/highz/sel/completeness_real_1062.csv 0.729 real_1062
#   sensitivity: the same with the magnitude column lowered by 0.225 (completeness_real_<prog>_shift.csv; label real_<prog>_aperture_loss_0.225)
$PY code/highz/19_final_table.py
#   cutouts of the reversed-control passes with every red-labelled filter detected were inspected: work/highz/sel/controls_reversed_verdicts.csv
$PY code/highz/21_controls.py
$PY code/highz/30_skydex_draft.py
$PY code/highz/31_stage.py "$SCRATCH_SKYDEX"                                             # SCRATCH_SKYDEX = a scratch copy of the Skydex repository, never the checkout itself
#   then, inside that copy:  python3 scripts/check_finding.py --offline findings/roman-pfac-edfs-z7-dropout-candidates.md
