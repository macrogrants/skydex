#!/bin/bash
# muse_psfhalo pipeline (see work/muse_psfhalo/RULES.md and HANDOFF.md).
# Each step gated: launched only when 1-min load <27 (gated_run.py), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_psfhalo/gated_run.py .venv/bin/python"
$G code/muse_psfhalo/00_stepzero.py
$G code/muse_psfhalo/01_select.py
$G code/muse_psfhalo/02_planted.py
$G code/muse_psfhalo/03_measure.py
$G code/muse_psfhalo/04_summary.py
$G code/muse_psfhalo/04b_excess.py
$G code/muse_psfhalo/05_figures.py
$G code/muse_psfhalo/05b_figfix.py
$G code/muse_psfhalo/05c_figstamps.py
$G code/muse_psfhalo/05d_figdet.py
$G code/muse_psfhalo/06_make_entry.py
