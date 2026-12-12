#!/bin/bash
# muse_psfshape pipeline (see work/muse_psfshape/RULES.md and HANDOFF.md).
# Each step gated: launched only when 1-min load <27 (gated_run.py), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_psfshape/gated_run.py .venv/bin/python"
$G code/muse_psfshape/01_select.py
for p in 1049 1062 1018; do $G code/muse_psfshape/02_fetch.py $p; done
$G code/muse_psfshape/03_measure.py
$G code/muse_psfshape/04_compare.py
$G code/muse_psfshape/05_figures.py
$G code/muse_psfshape/06_summary.py
