#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
gate() { L=$(cut -d" " -f1 /proc/loadavg); awk "BEGIN{exit !($L<40)}" || { echo "load gate fail load=$L (>=40, PLAN_BACKGROUND gate; never start >=48)"; exit 1; }; }
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/00_stepzero.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/01_tap.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/02_match.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/03_dispose.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/04_pixel.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/05_figs_tables.py
gate; nice -n 19 ionice -c3 $P code/muse_m13apclass/06_draft.py
