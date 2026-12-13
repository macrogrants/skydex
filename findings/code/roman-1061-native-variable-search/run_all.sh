#!/bin/sh
# gated sequential chain: 1 worker, start each only while 1-min load below 40, never at >=48
set -e
cd "$(dirname "$0")/../.."
gate() { L=$(cut -d" " -f1 /proc/loadavg); if [ $(echo "$L < 40" | bc) -ne 1 ]; then echo "load gate hold: $L"; exit 3; fi; }
run() { gate; echo "=== $1 load=$(cut -d" " -f1 /proc/loadavg)"; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1"; }
run code/muse_1061varnative/00_extract.py
run code/muse_1061varnative/01_ls.py
run code/muse_1061varnative/02_scramble.py
run code/muse_1061varnative/03_inject.py
run code/muse_1061varnative/04_disposition.py
run code/muse_1061varnative/05_pixel.py
run code/muse_1061varnative/06_make_fig_entry.py
