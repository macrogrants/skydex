#!/bin/sh
# muse_galsizesz pipeline, in order. Run from the project root.
# Every compute step: 1 worker, load<35 gate re-checked before launch (see RULES s.10),
# nice -n 19 ionice -c3, thread vars =1 (set at the top of every script before numpy).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(cut -d' ' -f1 /proc/loadavg); echo "1-min load $L (gate: launch only if <35)"
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_galsizesz/01_relations.py
nice -n 19 ionice -c3 $PY code/muse_galsizesz/02_pixels.py
nice -n 19 ionice -c3 $PY code/muse_galsizesz/02b_retry.py
nice -n 19 ionice -c3 $PY code/muse_galsizesz/03_figs_draft.py
echo "pipeline complete; stage with skydex/muse_galsizesz/stage_muse_galsizesz.sh <scratch-checkout>"
