#!/bin/bash
# muse_tidalstage - pipeline as executed (see work/muse_tidalstage/RULES.md incl. amendment A1).
# 1 worker, nice -n 19 ionice -c3, single-threaded env; check 1-minute load <27 before each
# compute step (start nothing at >=32). No git/PR/publishing by the agent.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L (gate: <27 to start)"
$PY code/muse_tidalstage/01_sample.py
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"
$PY code/muse_tidalstage/02_render_new.py
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"
$PY code/muse_tidalstage/03_classify.py
$PY code/muse_tidalstage/04_planted.py
$PY code/muse_tidalstage/05_checks.py
$PY code/muse_tidalstage/05b_nearest.py
$PY code/muse_tidalstage/06_make_entry.py
# stage into a scratch checkout + offline validator (coordinator runs any live validator)
bash skydex/muse_tidalstage/stage_muse_tidalstage.sh <scratch-checkout>
