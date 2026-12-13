#!/bin/bash
# muse_tidaldwarfs pipeline as executed (RULES.md incl. Amendment A1).
# 1 worker, nice -n 19 ionice -c3, single-threaded; launch only while load1 <27.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
gate(){ L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk "BEGIN{exit !($L<27)}" || { echo "GATE HOLD >=27"; exit 1; }; }
gate; $PY code/muse_tidaldwarfs/01_parents_zones.py
gate; $PY code/muse_tidaldwarfs/02_render401.py
gate; $PY code/muse_tidaldwarfs/03_pixel.py
gate; $PY code/muse_tidaldwarfs/04_checks.py
gate; $PY code/muse_tidaldwarfs/05_planted.py
$PY code/muse_tidaldwarfs/06_disposition_entry.py
bash skydex/muse_tidaldwarfs/stage_muse_tidaldwarfs.sh <scratch-checkout>
