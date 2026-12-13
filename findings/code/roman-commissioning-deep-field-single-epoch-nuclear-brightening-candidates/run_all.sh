#!/bin/sh
# muse_tdenuc chain: 1 worker, gated (start only while 1-min load < 35, per brief).
set -e
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { L=$(cut -d' ' -f1 /proc/loadavg); awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "load gate: $L >= 35, refusing"; exit 1; }; }
run() { gate; echo "=== $*"; nice -n 19 ionice -c3 .venv/bin/python "$@"; }
run code/muse_tdenuc/00_inventory.py
run code/muse_tdenuc/01_build.py
run code/muse_tdenuc/02_screen.py
run code/muse_tdenuc/03_vet.py
run code/muse_tdenuc/04_latent.py
run code/muse_tdenuc/05_known.py
run code/muse_tdenuc/06_summary.py
run code/muse_tdenuc/07_make_entry.py
echo DONE
