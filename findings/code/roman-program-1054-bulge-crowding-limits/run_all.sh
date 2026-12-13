#!/bin/sh
# muse_crowdbulge: bulge crowding limits in program 1054. Run from project root.
# Each step single-threaded, nice/ionice, load-gated (<27) by the caller.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=".venv/bin/python"; N="nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
$N $P code/muse_crowdbulge/01_density.py
for F in 0 3 5; do for D in wfi01 wfi18; do $N $P code/muse_crowdbulge/03_pixel_inject.py $F $D 12; done; done
$N $P code/muse_crowdbulge/04_catalogue_inject.py
$N $P code/muse_crowdbulge/05_analyse_figs.py
$N $P code/muse_crowdbulge/06_make_entry.py
$N $P code/muse_crowdbulge/07_webp.py
