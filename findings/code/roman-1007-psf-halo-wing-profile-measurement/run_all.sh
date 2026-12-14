#!/bin/bash
# muse_1007halo pipeline (see work/muse_1007halo/RULES.md and HANDOFF.md).
# Each step gated: launched only when 1-min load <40, never >=48 (gated_run.py), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_1007halo/gated_run.py .venv/bin/python"
$G code/muse_1007halo/00_stepzero.py
$G code/muse_1007halo/01_select.py
$G code/muse_1007halo/02_planted.py
$G code/muse_1007halo/03_measure.py
$G code/muse_1007halo/04_summary.py
$G code/muse_1007halo/04b_excess.py
$G code/muse_1007halo/05_figures.py
$G code/muse_1007halo/05b_figfix.py
$G code/muse_1007halo/05c_figstamps.py
$G code/muse_1007halo/05d_figdet.py
$G code/muse_1007halo/06_make_entry.py
