#!/bin/sh
set -e
cd "$(dirname "$0")/../.."
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting (>=27)"; exit 1; }; }
PY=.venv/bin/python
run() { gate; echo "== $1"; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$PY" "code/muse_gaiadr4alert/$1"; }
run 00_inventory.py
run 01_plan.py
run 02b_cones.py
run 03b_roman.py
run 05_gaia_stats.py
run 04_known.py
run 04b_retry.py
run 07_checks.py
run 07b_18ajn.py
run 06_table.py
run 08_figs.py
run 08b_skydex_grep.py
run 09_entry.py
echo "ALL DONE"
