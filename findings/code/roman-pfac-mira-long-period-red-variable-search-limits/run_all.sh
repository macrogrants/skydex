#!/bin/sh
# muse_miradeep: long-period (>30 d) red variables in PFAC 1084 (deepvar curves reused read-only).
# Run from the project root. Every step: 1 worker, threads=1 (set in-script before numpy),
# nice/ionice; check the 1-minute load is < 35 before starting a step (task gate).
set -e
PY=".venv/bin/python"
RUN="nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
$RUN $PY code/muse_miradeep/01_search.py
$RUN $PY code/muse_miradeep/02_controls.py
$RUN $PY code/muse_miradeep/03_vet.py
$RUN $PY code/muse_miradeep/04_catalogues.py
$RUN $PY code/muse_miradeep/05_figs_summary.py
$RUN $PY code/muse_miradeep/06_make_entry.py
echo "DONE muse_miradeep"
