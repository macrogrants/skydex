#!/bin/bash
# muse_mergers - pipeline as executed (see work/muse_mergers/RULES.md incl. amendments A1-A2).
# Every compute step was run gated: 1-min load <26 checked before each launch, cap 2 workers,
# nice -n 19 ionice -c3, single-threaded env vars set before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. parent samples + frozen catalogue ranking (cached L3-cell L4 cats in work/highz/cat/<prog>/, read-only)
for prog in 1049 1062 1084; do $PY code/muse_mergers/01_build_parent.py $prog; done
# 2. F158/F106 stamps for frozen top-20 per field + 10 controls per field, pixel stats, blind sheets
$PY code/muse_mergers/02_stamps.py
# 3. enlarged zooms for disturbed/clear candidates at bright+faint stretches
$PY code/muse_mergers/04_zoom.py MM-1049-02 MM-1049-04 MM-1049-07 MM-1049-08 MM-1049-09 MM-1049-16 MM-1049-18 MM-1049-20 MM-1049-21 MM-1049-22 MM-1049-30 MM-1062-04 MM-1062-07 MM-1062-08 MM-1062-09 MM-1062-11 MM-1062-13 MM-1062-18 MM-1062-23 MM-1062-27 MM-1062-29 MM-1084-19
# 4. visual classifications + summary counts (classifications recorded by hand from the blind sheets)
$PY code/muse_mergers/05_summary.py
# 5. SIMBAD (control first) + Skydex index cones for the clear cases
$PY code/muse_mergers/03_checks.py work/muse_mergers/clear.csv 10
# 6. draft entry + cutouts + tables bundle
$PY code/muse_mergers/06_make_entry.py
# 7. stage into a scratch checkout + offline validator (coordinator runs the live validator)
bash skydex/muse_mergers/stage_muse_mergers.sh <scratch-checkout>
