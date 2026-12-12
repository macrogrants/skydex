#!/bin/bash
# muse_dustlane pipeline as executed (RULES.md incl. amendments A1-A3).
# Every compute step run gated: 1-min load <26 checked before each launch, cap 1 computing
# worker, nice -n 19 ionice -c3, single-threaded env vars set before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. ranked parent samples from cached catalogues (mergers consolidated parents, read-only)
$PY code/muse_dustlane/01_build.py
# 2. F158 + second-filter stamps for frozen top-20 per field + 10 controls per field, blind sheets
$PY code/muse_dustlane/02_stamps.py
# 3. zooms for edge-on candidates (asinh + faint linear, both filters)
$PY code/muse_dustlane/04_zoom.py DL-1049-01 DL-1049-02 DL-1049-03 DL-1049-04 DL-1049-06 DL-1049-07 DL-1049-08 DL-1049-09 DL-1049-10 DL-1049-11 DL-1049-13 DL-1049-14 DL-1049-16 DL-1049-17 DL-1049-18 DL-1049-19 DL-1049-20 DL-1049-21 DL-1049-23 DL-1049-25 DL-1049-26 DL-1049-27 DL-1049-29 DL-1049-30 DL-1062-01 DL-1062-03 DL-1062-06 DL-1062-07 DL-1062-10 DL-1062-11 DL-1062-14 DL-1062-16 DL-1062-17 DL-1062-20 DL-1062-27 DL-1062-28 DL-1062-29 DL-1049-05 DL-1049-15 DL-1062-15 DL-1062-18 DL-1062-22 DL-1049-22
# 4. blind injections (07_inject.py as shipped is the v3 design; v1/v2 params in RULES A2-A3), classified blind, scored vs truth
# 5. visual classifications (recorded in 05_summary.py) + summary
$PY code/muse_dustlane/05_summary.py
# 6. SIMBAD (NGC 4631 control) + Skydex cones; Skydex all-90 via match.py --csv
$PY code/muse_dustlane/03_checks.py work/muse_dustlane/check_input.csv 10
# 7. draft limits entry + cutouts + tables bundle
$PY code/muse_dustlane/06_make_entry.py
# 8. stage into scratch checkout + planted-file test + offline validator (coordinator: live validator)
bash skydex/muse_dustlane/stage_muse_dustlane.sh <scratch-checkout>
