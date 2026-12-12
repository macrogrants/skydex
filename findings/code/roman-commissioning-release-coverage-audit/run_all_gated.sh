#!/bin/sh
# Gated launcher: refuse to start the heavy parse/count steps at 1-min load >=27 (RULES sec.8).
set -e
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" 'BEGIN{exit !(l<27)}' || { echo "LOAD GATE >=27: not starting $1" >&2; exit 1; }; }
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate 01_count_keys; nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/01_count_keys.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/02_crosscheck.py
gate 03_second_method; sh code/muse_coverage/03_second_method.sh
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/04_wcs_sample.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/05_report.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/06_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/07_draft.py
