#!/bin/bash
# muse_redcompact pipeline (see work/muse_redcompact/RULES.md, frozen 2026-12-12 11:36 UTC)
# Run from project root. One worker at a time here; coordinator amendment 2026-12-12 allows 2.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
for p in 1062 1084 1049; do
  L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L before build $p"
  nice -n 19 ionice -c3 $PY -u code/muse_redcompact/01_build.py $p
done
L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L before select"
nice -n 19 ionice -c3 $PY -u code/muse_redcompact/02_select.py
# pixel verification (04) and epochs (05) run per candidate list; known checks (03) after pixel pass
nice -n 19 ionice -c3 $PY -u code/muse_redcompact/04_pixel.py
nice -n 19 ionice -c3 $PY -u code/muse_redcompact/05_epochs.py
nice -n 19 ionice -c3 $PY -u code/muse_redcompact/03_known.py
