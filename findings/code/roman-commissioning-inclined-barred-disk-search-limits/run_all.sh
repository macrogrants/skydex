#!/bin/bash
# muse_barredgalaxies pipeline as executed (RULES.md incl. amendments A1-A2).
# Every compute step gated: 1-min load <35 checked before each launch, cap 1 computing
# worker, nice -n 19 ionice -c3, single-threaded env vars set before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. ranked parent samples from cached catalogues (mergers consolidated parents, read-only)
$PY code/muse_barredgalaxies/01_build.py
# 2. F158 + second-filter stamps for frozen top-20 per field + 10 controls per field, blind sheets
$PY code/muse_barredgalaxies/02_stamps.py
# 3. zooms for 16 prelim clear/weak/ambiguous cases (list in work/.../zoom_list.txt)
$PY code/muse_barredgalaxies/04_zoom.py work/muse_barredgalaxies/zoom_list.txt
# 4. blind injections v1 (07) classified blind all-nobar, then v2 (07b, Amendment A2) classified blind; scored by 08
$PY code/muse_barredgalaxies/07_inject_gen.py
$PY code/muse_barredgalaxies/07b_inject_gen2.py
# 5. visual classifications (recorded in classifications.csv from sheet/zoom viewing) + summary
$PY code/muse_barredgalaxies/05_summary.py
# 6. SIMBAD (NGC 1300 control) + Skydex cones for bar-weak cases
$PY code/muse_barredgalaxies/03_checks.py work/muse_barredgalaxies/check_input.csv 10
# 7. injection scoring (only after blind classifications recorded)
$PY code/muse_barredgalaxies/08_inject_score.py work/muse_barredgalaxies/inject_classified.csv
$PY code/muse_barredgalaxies/08_inject_score.py work/muse_barredgalaxies/inject2_classified.csv work/muse_barredgalaxies/inject2_truth.csv inject2
# 8. draft limits entry + cutouts + tables bundle
$PY code/muse_barredgalaxies/06_make_entry.py
# 9. stage into scratch checkout + planted-file test + offline validator (coordinator: live validator)
bash skydex/muse_barredgalaxies/stage_muse_barredgalaxies.sh <scratch-checkout>
