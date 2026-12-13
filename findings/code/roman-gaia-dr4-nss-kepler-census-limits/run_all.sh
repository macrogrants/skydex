#!/bin/sh
# muse_kepnss4 pipeline (frozen RULES 2026-12-13T16:00Z). Run from project root.
# Each step: 1 worker, load gate checked in shell before launch (skip if >=35).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L"; awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate: not launching"; exit 1; }; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/01_fetch.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/02_canary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/03_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/04_cones.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/05_pixels.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepnss4/06_make_entry.py
echo DONE
