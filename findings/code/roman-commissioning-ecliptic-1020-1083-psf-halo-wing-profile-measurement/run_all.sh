#!/bin/bash
# muse_ecliptichalo pipeline (see work/muse_ecliptichalo/RULES.md and HANDOFF.md).
# Each step gated: launched only when 1-min load <40 (never >=48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_ecliptichalo/gated_run.py .venv/bin/python"
$G code/muse_ecliptichalo/00_stepzero.py
$G code/muse_ecliptichalo/01_select.py
$G code/muse_ecliptichalo/02_planted.py
$G code/muse_ecliptichalo/03_measure.py
$G code/muse_ecliptichalo/04_summary.py
$G code/muse_ecliptichalo/04b_excess.py
$G code/muse_ecliptichalo/05_figures.py
$G code/muse_ecliptichalo/06_make_entry.py
