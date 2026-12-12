#!/bin/sh
# muse_snr pipeline (each step load-gated / single-threaded; see RULES.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
$P code/muse_snr/01_inventory.py
nice -n 19 ionice -c3 $P code/muse_snr/02_build_maps.py 0 &
nice -n 19 ionice -c3 $P code/muse_snr/02_build_maps.py 1 &
wait
nice -n 19 ionice -c3 $P code/muse_snr/03_search.py 0 &
nice -n 19 ionice -c3 $P code/muse_snr/03_search.py 1 &
wait
$P code/muse_snr/07_summary.py
nice -n 19 ionice -c3 $P code/muse_snr/04_inject.py
$P code/muse_snr/05_catalog.py
nice -n 19 ionice -c3 $P code/muse_snr/06_verify.py
nice -n 19 ionice -c3 $P code/muse_snr/09_poscontrol.py
$P code/muse_snr/10_figures.py
$P code/muse_snr/08_make_entry.py
