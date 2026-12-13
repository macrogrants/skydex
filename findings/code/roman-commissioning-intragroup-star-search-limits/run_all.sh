#!/bin/sh
# muse_intragroupstars: rebuild all tables/figures/entry from cached public catalogues.
# Run from project root. One worker; load gate <35 checked before each heavy step.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { L=$(cut -d' ' -f1 /proc/loadavg); awk "BEGIN{exit !($L<35)}" || { echo "load $L >=35, not starting $1" >&2; exit 1; }; }
gate calibrate
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/01_calibrate.py
gate build
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/02_build_sample.py 1049 1061 1062 1084
gate counts
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/03_counts.py
gate inject
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/04_inject.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/05_figs_tables.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_intragroupstars/06_make_entry.py
echo done
