#!/bin/bash
# muse_quench run_all (actual executed order; each step gated: check 1-min
# load <27 before launch, never launch at >=32, cap 1 worker, nice -n 19
# ionice -c3, thread env=1 in shell and script tops)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_quench/01_stepzero.py
$PY code/muse_quench/01b_freeze.py
# thresholds.json + RULES Amendment A1 frozen here, BEFORE fractions (see RULES.md)
$PY code/muse_quench/02_fractions.py
$PY code/muse_quench/03_inject_colour.py
$PY code/muse_quench/04_plots.py
$PY code/muse_quench/05_make_entry.py
bash skydex/muse_quench/stage_muse_quench.sh /path/to/scratch-checkout
