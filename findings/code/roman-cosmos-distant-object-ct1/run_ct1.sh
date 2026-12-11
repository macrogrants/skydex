#!/bin/sh
# Command sequence that produced the CT1 numbers (Roman program 1049, COSMOS field).
# These are the CT1 lines of the project's run_all.sh, in order. They were run one by one on 2026-12-11;
# the sequence has not been re-executed end to end from a clean copy.
# PY = Python 3.12 with numpy scipy pandas pyarrow asdf gwcs roman_datamodels astropy pillow requests
# T  = directory holding these scripts;  W = work directory;  F = $W/followup
# Earlier steps (catalogue download, pre-registered selection, vetoes, forced photometry: scripts 01-12 of the
# same project) produce the candidate list cands_CT1.csv with one row: CT1,150.22135,2.37278
$PY $T/20_moving_object.py cosmos1049 CT1 E3
# CT1 known-object check from Roman's own position (L2), with positive controls
$PY $T/24_l2_known_objects.py cosmos1049 CT1 E3
# ---- follow-up 2: CT1 at the other program-1049 epochs, orbit, linkage with known short-arc objects ----
# Rules and tolerances were written to $W/followup/CT1_recovery_tolerances.txt BEFORE the searches; that file is not regenerated.
$PY $T/28_ct1_family.py cosmos1049 CT1 E3                      # orbit family from the 12-08 arc, predicted regions, coverage
$PY $T/29_ct1_search.py cosmos1049 CT1 E3 > $F/search_CT1_E3.log   # control: tracklet finder on the detection epoch (returns CT1)
for ep in E2 E1; do $PY $T/29_ct1_search.py cosmos1049 CT1 $ep > $F/search_CT1_$ep.log; done           # search + mirrored/rotated/flipped controls
for ep in E2 E1; do $PY $T/29_ct1_search.py cosmos1049 CT1 $ep --inject 300 > $F/search_CT1_${ep}_injection.log; done
for a in 0 30,60 120,150 210,240 300,330; do $PY $T/29_ct1_search.py cosmos1049 CT1 E2 --rot-controls $a > $F/search_CT1_E2_rotcontrols_$a.log; done   # post-hoc calibration of the match cost (0 = real)
$PY $T/31_known_in_epochs.py cosmos1049 CT1 > $F/known_in_epochs.log     # known objects per epoch from Roman; tracklet-finder recovery
$PY $T/30_ct1_family_control.py --chain 535021 393433 876088             # propagation / family / orbit-match controls on known objects
$PY $T/31b_fetch_mpc.py CT1 6 535021 "2022 BO71" "2024 OK20" 809689
# orbit from the two Roman epochs (E2 match = row 1401 of tracklets_cosmos1049_E2.csv); also writes cosmos1049/cands_CT1E2.csv
$PY $T/34_ct1_orbit.py cosmos1049 CT1 E3 --track E2:1401 > $F/CT1_orbit.log
# the same with the single Rubin alert found by the archive-coverage agent (work/archives/ct1/ct1_lsst_match.json), kept separate
$PY $T/34_ct1_orbit.py cosmos1049 CT1 E3 --no-linkage --track E2:1401 --tag _withX05 --extra X05,61382.2973084245,150.210310,2.378197,0.15,X05 > $F/CT1_withX05_orbit.log
$PY $T/06_forced.py cosmos1049 $W/cosmos1049/cands_CT1E2.csv CT1E2 --threads 1
$PY $T/12_montage.py cosmos1049 CT1E2 CT1E2b 150.192431 2.556283
# linkage test of the 12-08 arc against the named short-arc objects (with guard), and the fitter controls on 535021
for d in "2026 BB15" "2026 BD15" "2026 DP64" "2026 EW138"; do $PY $T/32_linkage.py cosmos1049 CT1 E3 "$d" --guard > $F/linkage_CT1_$(echo $d | tr ' ' '_').log; done
$PY $T/32_linkage.py cosmos1049 CT1 E3 "2026 DS78" > $F/linkage_CT1_2026_DS78.log      # 742 positions: guard not run (slow)
$PY $T/32_linkage.py cosmos1049 CT1 E3 535021 --stn X05 --tag ctrl_535021_X05_true --cand 150.498783 2.801811 -0.5082 -0.2712 --guard > $F/linkage_ctrl_535021_X05_true.log
# (a control with the full 2012-2026 arc of 535021 was tried and FAILED: 32_linkage.py starts from a linear attributable, which is
#  meaningless for a multi-opposition arc; log kept as $F/linkage_ctrl_535021_all_FAILED.log; not part of the sequence)
$PY $T/35_ct1_itf.py CT1 "" _withX05
$PY $T/36_ct1_summary.py cosmos1049 CT1 CT1E2 E2
$PY $T/37_ct1_ephemeris.py CT1 X05 - _withX05 > $F/CT1_ephemeris_X05.log       # predicted ground-based positions, geometry at the Roman epochs
$PY $T/38_ct1_skydex_neighbours.py CT1 - _withX05   # allowed orbits at the dates of nearby Skydex moving objects and a ZTF alert
$PY $T/40_skydex_ct1_assets.py      # cutouts and the astrometry table for the page
$PY $T/39_ct1_independent_fit.py           # independent ranging fit (reads skydex/ct1/astrometry.csv, so run after 40)
