#!/bin/sh
# muse_movinggroups pipeline. Gate: launch worker only while 1-min load < 35 (RULES).
set -e
cd .
L=$(cut -d' ' -f1 /proc/loadavg)
echo "load=$L gate<35"
awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate: not launching"; exit 1; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/01_load.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/02_cluster.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/03_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/04_skydex.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/05_injdiag.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/06_inj_tight.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_movinggroups/07_make_entry.py
