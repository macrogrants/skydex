#!/bin/bash
# muse_1043halo pipeline (see work/muse_1043halo/RULES.md and HANDOFF.md).
# Each step gated: launched only while 1-min load <40 (never >=48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
G=".venv/bin/python code/muse_1043halo/gated_run.py .venv/bin/python"
$G code/muse_1043halo/00_stepzero.py
$G code/muse_1043halo/01_select.py
$G code/muse_1043halo/02_planted.py
$G code/muse_1043halo/03_measure.py
$G code/muse_1043halo/04_summary.py
$G code/muse_1043halo/04b_excess.py
$G code/muse_1043halo/05_figures.py
$G code/muse_1043halo/05b_figfix.py
$G code/muse_1043halo/05c_figfix2.py
$G code/muse_1043halo/06_make_entry.py
