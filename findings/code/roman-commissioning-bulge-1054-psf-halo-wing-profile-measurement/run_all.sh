#!/bin/bash
# muse_bulgehalo pipeline (see work/muse_bulgehalo/RULES.md and HANDOFF.md).
# Each step gated: launched only when 1-min load <40 (never >=48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_bulgehalo/gated_run.py .venv/bin/python"
$G code/muse_bulgehalo/00_stepzero.py
$G code/muse_bulgehalo/00b_isolation.py
$G code/muse_bulgehalo/01_select.py
$G code/muse_bulgehalo/02_planted.py
$G code/muse_bulgehalo/03_measure.py
$G code/muse_bulgehalo/04_summary.py
$G code/muse_bulgehalo/04b_excess.py
$G code/muse_bulgehalo/05_figures.py
$G code/muse_bulgehalo/06_make_entry.py
