#!/bin/sh
# muse_crowding: completeness vs crowding in LMC program 1018. Run from project root.
# Each step single-threaded, nice/ionice, load-gated (<27) by the caller.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=".venv/bin/python"; N="nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
$N $P code/muse_crowding/01_crowding_metric.py
$N $P code/muse_crowding/02_catalogue_inject.py
for D in wfi07 wfi15 wfi01; do $N $P code/muse_crowding/03_pixel_inject.py $D 15; done
$N $P code/muse_crowding/04_pixel_analyse.py
$N $P code/muse_crowding/05_tables_figs.py
$N $P code/muse_crowding/06_secondary_diag.py
$N $P code/muse_crowding/07_fig2.py
$N $P code/muse_crowding/08_webp.py
