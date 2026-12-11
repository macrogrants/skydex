#!/bin/sh
# Multi-date bulge search of Roman program 1054 (agent directory bulge2).  Run from the project root.
# Reads the earlier agent's compact catalogues and F146 light-curve matrices in work/bulge (never writes there).
# Network: public STScI bucket (catalogues, cal images by range requests), OGLE / KMTNet pages (copied from
# work/bulge/ext), OGLE OCVS, ESO catalogue TAP (VIRAC2), SIMBAD, AAVSO VSX, ESA Gaia, HEASARC.
set -e
PY="nice -n 19 ionice -c3 .venv/bin/python"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1; N=${N:-8}
B=code/bulge2; W=work/bulge2
$PY $B/01_fetch.py F184 6; $PY $B/01_fetch.py F062 6      # per-exposure L4 catalogues not kept by the earlier agent
$PY $B/02_map.py                                         # geometric footprint per filter / epoch, area with N dates
$PY $B/03_index.py                                       # catalogue units + sky tiles
$PY $B/05_known.py events                                # OGLE EWS + KMTNet 2026 events, predicted magnification per epoch
$PY $B/05b_ocvs.py                                       # known variables: OGLE OCVS (mosaic) + VSX/VIVACE (six fields)
# cuts.json was written before the next steps produced any survivor list (amendments are dated inside it)
$PY $B/04_tiles.py $N                                    # multi-date differential photometry, one sky tile at a time
$PY $B/12_quality.py                                     # measured quality per unit, stars / area with N good dates
$PY $B/07_select.py $N                                   # classes A, B, C + controls: cutflow.csv, pass_*.csv, sig213.csv
$PY $B/08_inject.py $N 3                                 # injection-recovery through the selection
$PY $B/10_post.py                                        # frozen survivor list, known-variable match, achromatic test on variables
$PY $B/11_recover.py                                     # blind recovery of the 2026 events and of S00200
$PY $B/09_virac.py $W/select/s3_input.csv $W/select/s3_virac.csv 4          # VVV baseline (ESO TAP)
$PY $B/15_s3s4.py s3                                     # apply S3, write the pixel-stage target list
# (null samples: select/s3_null_input.csv through 09_virac.py; select/s4_null_targets.csv through 06_forced.py; both
#  drawn inline on 2026-12-11 with fixed seeds, see cuts.json amendment 4)
FORCED_FAST=1 $PY $B/06_forced.py $W/select/s4_all_targets.csv 4            # forced pixel photometry: S3 survivors + 40 null stars
$PY $B/06_forced.py $W/known_targets.csv 4               # ... and of the known events with predicted change > 0.1 mag
$PY $B/16_known_pixel.py                                 # pixel-level comparison of the known events with their predictions
$PY $B/15_s3s4.py s4                                     # apply S4, final list (final.csv)
# bright channel (cuts.json amendment 3, added AFTER unblinding because S00200 was not recovered blind)
BULGE2_SATOK=1 $PY $B/04_tiles.py 6                      # tiles_sat: saturated-flag measurements kept
BULGE2_CHANNEL=bright $PY $B/07_select.py 6
BULGE2_CHANNEL=bright $PY $B/10_post.py
BULGE2_CHANNEL=bright $PY $B/11_recover.py
$PY $B/09_virac.py $W/select_bright/s3_input.csv $W/select_bright/s3_virac.csv 3
BULGE2_CHANNEL=bright $PY $B/15_s3s4.py s3               # (targets not already in the main list: select_bright/s4_new_targets.csv, made inline)
FORCED_FAST=1 $PY $B/06_forced.py $W/select_bright/s4_new_targets.csv 4
BULGE2_CHANNEL=bright $PY $B/15_s3s4.py s4               # final_bright.csv
$PY $B/15b_merge.py                                      # candidates_list.csv = main final list + new bright-channel objects
# third date from the 10-12 visit (F158 colour relation), VVV light curves, per-candidate products, checks, grades
$PY $B/03b_index_e4.py
FORCED_DIR=forced_e4 $PY $B/06_forced.py $W/select/e4_targets.csv 4 F158,F129,F184,F213
$PY $B/19_e4.py $W/select/e4_targets.csv $W/cand/e4.csv
$PY $B/18_virac_lc.py $W/select/s3_table.csv $W/select/s4_targets.csv $W/cand/virac_lc_summary.csv
$PY $B/18_virac_lc.py $W/select_bright/s3_table.csv $W/select_bright/s4_new_targets.csv $W/cand/virac_lc_summary_bright.csv
$PY $B/13_candidates.py $W/candidates_list.csv $W/select/s3_table_all.csv $W/cand/e4.csv      # light curves, chromatic test, fits, plots
$PY $B/17_context.py $W/candidates_list.csv $W/cand/context.csv
.venv/bin/python code/skydex/build_index.py
$PY $B/14_xmatch.py $W/candidates_list.csv $W/cand/xmatch.csv               # catalogue checks incl. Skydex match
$PY $B/20_grade.py                                       # candidates_final.csv with descriptive grades
.venv/bin/python code/skydex/tns_mirror.py csv $W/candidates_list.csv ra dec id 5 > $W/cand/tns_mirror_5as.txt      # TNS via the cached Fink mirror (TNS itself not queried)
# ---------------------------------------------------------------- follow-up of 2026-12-11 (deeper checks, controls through the later stages, Skydex draft)
# whole stamps of every exposure in all eight filters for the lead and the three other three-filter objects (work/bulge2/deep/targets4.csv: id,ra,dec)
FORCED_DIR=deep FORCED_KEEP=1 FORCED_HALF=135 $PY -u $B/06_forced.py $W/deep/targets4.csv 2 F213,F184,F062,F146,F087,F106,F129,F158
$PY -W ignore $B/24_deep.py B2_30_25_33433 267.812356 -29.004034                 # difference-image centroids, PSF and flags, per-exposure table, 10-12 estimates
$PY -W ignore $B/24_deep.py BR_13_38_2311 265.844783 -27.770732 F213:E3:E5,F184:E3:E5,F062:E3:E5
$PY -W ignore $B/24_deep.py BR_17_42_6951 266.253102 -27.391424 F213:E3:E5,F184:E3:E5,F062:E3:E5
$PY -W ignore $B/24_deep.py BR_11_33_1755 265.604014 -28.259239 F213:E3:E5,F184:E3:E5,F062:E3:E5
$PY -W ignore $B/25_lead_fits.py B2_30_25_33433                                  # colour test, joint point-lens fits with ranges, non-lensing rises (about 30 minutes)
# controls pushed through the baseline, pixel and grade stages; catalogued variables graded as if new
$PY $B/22_controls.py list
$PY -u $B/09_virac.py $W/control/ctrl_s3_input_main.csv $W/control/ctrl_virac_main.csv 2
$PY -u $B/09_virac.py $W/control/ctrl_s3_input_bright.csv $W/control/ctrl_virac_bright.csv 2
$PY $B/22_controls.py s3
# (control/real_s3_recomputed.csv, knownvar_targets.csv, pixel_targets.csv, grade_list.csv and grade_s3.csv were made inline from these tables; the rule is 22_controls.s3rule)
FORCED_DIR=forced_ctrl FORCED_FAST=1 $PY -u $B/06_forced.py $W/control/pixel_targets.csv 3
$PY -W ignore $B/23_control_grade.py
CAND_OUT_DIR=control/cand $PY -W ignore $B/18_virac_lc.py $W/control/grade_s3.csv $W/control/grade_list.csv $W/control/virac_lc_summary.csv
CAND_OUT_DIR=control/cand CAND_FORCED_DIR=forced_ctrl NPROC=2 $PY -W ignore $B/13_candidates.py $W/control/grade_list.csv $W/control/grade_s3.csv
# earlier-year alerts (lists fetched with curl, generic client, into work/bulge2/ext/alerts_prev: www.astrouw.edu.pl/ogle/ogle{3,4}/ews/<year>/lenses.par, kmtnet.kasi.re.kr/~ulens/event/<year>/)
.venv/bin/python -I $B/27_prev_alerts.py $W/candidates_list.csv $W/cand/prev_alerts.csv
.venv/bin/python code/skydex/tns_mirror.py csv $W/deep/gradeA_new20.csv ra dec id 30 > $W/cand/tns_mirror_gradeA_30as.txt   # plus the control cone 263.03981 73.05540 10
# Skydex draft
$PY -W ignore $B/26_assets.py skydex/bulge2                                      # WebP cutouts + cutouts.json
$PY -W ignore $B/28_skydex_tables.py skydex/bulge2/attach                        # tables and scrubbed scripts
.venv/bin/python skydex/bulge2/make_entry.py                                     # entry header and plot from the tables
