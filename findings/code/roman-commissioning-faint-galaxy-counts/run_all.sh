#!/bin/bash
# muse_faintcounts run_all (actual executed order; each long step gated:
# 1-min load <27 before launch, cap 1 worker, nice -n 19 ionice -c3,
# thread env=1 in shell and script tops)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for prog in 1049 1062 1084; do $PY code/muse_faintcounts/01_build.py $prog; done
for prog in 1049 1062 1084; do $PY code/muse_faintcounts/01b_dedup.py $prog; done
$PY code/muse_faintcounts/02_bright_diag.py
# thresholds.json + RULES Amendment A1 frozen here, before counts (see RULES.md)
for prog in 1049; do $PY code/muse_faintcounts/08_area.py $prog; done
for prog in 1049 1062 1084; do $PY code/muse_faintcounts/03_inject.py $prog 4000; done
$PY code/muse_faintcounts/04_counts.py
$PY code/muse_faintcounts/05_plots.py
$PY code/muse_faintcounts/06_make_entry.py
bash skydex/muse_faintcounts/stage_muse_faintcounts.sh /path/to/scratch-checkout
