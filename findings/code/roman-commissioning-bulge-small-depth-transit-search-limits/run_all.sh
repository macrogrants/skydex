#!/bin/sh
# muse_bulgetransit full chain (1 worker, load<27 gate in run_queue.py). Run from project root.
set -e
PY=.venv/bin/python
E="OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
run(){ nice -n 19 ionice -c3 env $E $PY "$@"; }
run code/muse_bulgetransit/run_queue.py search
run code/muse_bulgetransit/03_collect.py
run code/muse_bulgetransit/07_figures.py
run code/muse_bulgetransit/04_pixelvet.py --cap 30
run code/muse_bulgetransit/05_catalogue.py
run code/muse_bulgetransit/06_simbad.py
run code/muse_bulgetransit/run_queue.py inject f0_n2_wfi01 f0_n2_wfi10 f1_n2_wfi01 f1_n2_wfi10 f2_n2_wfi01 f2_n2_wfi10 f3_n2_wfi01 f3_n2_wfi10 f4_n2_wfi01 f4_n2_wfi10 f5_n2_wfi01 f5_n2_wfi10
run code/muse_bulgetransit/08_inject_summary.py
run code/muse_bulgetransit/07_figures.py
run code/muse_bulgetransit/09_entry.py
