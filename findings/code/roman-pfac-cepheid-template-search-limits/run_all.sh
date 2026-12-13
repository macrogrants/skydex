#!/bin/sh
# muse_ceph chain. Run from project root. Every step: load gate <35 before launch,
# nice/ionice, threads=1 (also set in each script before numpy import).
set -e
gate() { L=$(cut -d' ' -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate: >=35, not launching"; exit 1; }; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/01_search.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/02_controls.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/03_vet.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/04_catalogues.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/05_figs_summary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_ceph/06_make_entry.py
echo "DONE muse_ceph run_all"
