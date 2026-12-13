#!/bin/sh
set -e
# gated launches: check 1-min load <27 before each computing step; exit (do not launch) at >=27
gate(){ L=$(cut -d" " -f1 /proc/loadavg); echo "load $L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "GATE HOLD load=$L"; exit 3; }; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/01_audit.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/02_pa_test.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/03_fetch.py 1049 1061 1062 1084
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/04_build_sources.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/05_measure.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/06_pixels.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/07_figures.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/08_tables.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_clustershear/09_make_entry.py
