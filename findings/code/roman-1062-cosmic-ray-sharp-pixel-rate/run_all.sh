#!/bin/bash
# muse_edfcosmic pipeline (see RULES.md). Each step gated: launched only
# while 1-min load < 40 (never at >= 48), 1 worker, nice -n 19
# (ionice -c3 where available), single-threaded numeric env.
# Run from the project root. Census/catrows re-check the gate per fetch
# and are resumable (rerun resumes from saved npz/csv).
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
G=".venv/bin/python code/muse_edfcosmic/gated_run.py .venv/bin/python"
$G code/muse_edfcosmic/01_inventory.py
$G code/muse_edfcosmic/02_pilot.py
$G code/muse_edfcosmic/03_planted.py
$G code/muse_edfcosmic/04_census.py
$G code/muse_edfcosmic/05_analyze.py
$G code/muse_edfcosmic/06_catrows.py
$G code/muse_edfcosmic/07_figures.py
$G code/muse_edfcosmic/08_make_entry.py
echo "ALL_DONE: outputs in work/muse_edfcosmic; draft in skydex/muse_edfcosmic"
