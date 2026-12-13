#!/bin/bash
# muse_gaia4var run_all: sequential, 1 worker, load gate <35 checked in shell before each step.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ L=$(cut -d' ' -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate >=35, stop"; exit 1; }; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/00_inventory.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/01_gaia_query2.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/02_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/03_dedupe.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/04_tierA_1084.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/05_tierB_visit.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/06_summary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/06b_adjudicate.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/07_pixel_tierB.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/08_vet_screenobj.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4var/09_make_entry.py
echo DONE
