#!/bin/bash
# muse_shellgal: stellar-shell galaxies in deep fields 1049/1062/1084.
# One worker at a time, load gate <35 before each launch (see RULES.md).
# Run from the project root.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_shellgal/01_build.py
for prog in 1049 1062 1084; do nice -n 19 ionice -c3 $PY code/muse_shellgal/02_stamps.py $prog; done
# render-failed frozen top targets (see replacements.csv) are patched by 07_replace.py,
# then 02_stamps.py is rerun for the affected programs (existing stamps are skipped).
nice -n 19 ionice -c3 $PY code/muse_shellgal/03_stats.py
nice -n 19 ionice -c3 $PY code/muse_shellgal/05_dedupe.py
nice -n 19 ionice -c3 $PY code/muse_shellgal/08_classify.py
nice -n 19 ionice -c3 $PY code/muse_shellgal/09_make_entry.py
# zooms for preliminary/bump-flagged cases (04_zoom.py) and candidate checks (06_checks.py)
# were run interactively during classification; see work/muse_shellgal/zoom/ and RULES.md.
