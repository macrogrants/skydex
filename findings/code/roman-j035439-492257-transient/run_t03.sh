#!/bin/sh
# Command sequence for the T03 numbers (Roman program 1062). These are lines of the project's run_all.sh, in order.
# They were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy.
# PY = Python 3.12 with numpy scipy pandas pyarrow asdf gwcs roman_datamodels astropy pillow requests
# T = directory holding these scripts; W = work directory. 01_fetch_catalogs.py downloads the per-exposure catalogues first.
# ---- hltds1062 ----
$PY $T/03_select.py hltds1062
$PY $T/04_gaia.py hltds1062 57.9 59.9 -49.9 -48.6
$PY $T/05_veto_summary.py hltds1062             # -> counts_summary.csv (real vs scrambled vs same-epoch), tiers_veto.csv
$PY $T/10_zpcheck.py hltds1062 E1 E2            # epoch zero-point offsets per filter
$PY $T/11_injection.py hltds1062 E2 E1          # catalogue-level injection/recovery
$PY $T/18_gaia_variables.py hltds1062 E1 E2     # known-variable recovery attempt
$PY $T/15_area_depth.py hltds1062 E2 E1
$PY $T/05b_make_cands.py hltds1062 T real T $W/hltds1062/cands_Treal.csv           # T01..T10 (cands_T03.csv = header + the T03 row)
$PY $T/05b_make_cands.py hltds1062 T ctrl_scramble C $W/hltds1062/cands_Tctrl.csv  # C01..C08
$PY $T/05b_make_cands.py hltds1062 F real F $W/hltds1062/cands_F.csv               # F01..F12
$PY $T/06_forced.py hltds1062 $W/hltds1062/cands_Treal.csv Treal --threads 4
$PY $T/06_forced.py hltds1062 $W/hltds1062/cands_Tctrl.csv Tctrl --one-per-visit --threads 4
$PY $T/08_forced_summary.py hltds1062 Treal $W/hltds1062/cands_Treal.csv
$PY $T/08_forced_summary.py hltds1062 Tctrl $W/hltds1062/cands_Tctrl.csv
$PY $T/06_forced.py hltds1062 $W/hltds1062/cands_F.csv F --one-per-visit --threads 4
$PY $T/17_fluxchange_confirm.py hltds1062 F $W/hltds1062/cands_F.csv E2 E1
# candidate T03
$PY $T/06_forced.py hltds1062 $W/hltds1062/cands_T03.csv T03 --threads 4
$PY $T/08_forced_summary.py hltds1062 T03 $W/hltds1062/cands_T03.csv
$PY $T/09_candidate_catalog_rows.py hltds1062 T03 58.66332 -49.38262
$PY $T/16_t03_measurements.py hltds1062 T03 58.66332 -49.38262
$PY $T/14_shape_checks.py hltds1062 T03 T03 E2
$PY $T/13_detector_recurrence.py 1 105.05 2330.5 1062
$PY $T/13_detector_recurrence.py 10 4062.25 2329.2 1062
$PY $T/12_montage.py hltds1062 T03 T03 58.66332 -49.38262
$PY $T/07_crossmatch.py hltds1062 $W/hltds1062/cands_T03.csv T03 --times 2026-10-11T19:00:00
# T03 coverage by any program: sky cells from L3 names (one pass over keys.tsv, then per-cell geometry from asn.json)
nice -n 19 ionice -c3 grep -E "_0(5[4-9]|6[0-3])[mp](4[6-9]|5[0-3])x[0-9]+y[0-9]+_" data/index/keys.tsv > $W/followup/keys_skycells_near_T03.tsv
for p in 1062 1061 1089; do $PY $T/27_skycell_coverage.py 58.66332 -49.38262 $p $W/followup/keys_skycells_near_T03.tsv $W/followup/T03_skycell_ref$p; done
# archive coverage and image photometry at the position (separate tool): coverage.py 58.66332 -49.38262 ; followup_t03.py
$PY tns_mirror.py fetch 2024 2025 2026 ; $PY tns_mirror.py cone 58.66332 -49.38262 1200 ; $PY tns_mirror.py cone 263.03981 73.05540 10   # second line is the control
$PY $T/50_skydex_t03_assets.py ; $PY make_entry.py
