#!/bin/bash
# muse_kephalo pipeline (see work/muse_kephalo/RULES.md).
# Each step gated: launched only when 1-min load <40 (gated_run.py; never >=48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_kephalo/gated_run.py .venv/bin/python"
$G code/muse_kephalo/00_stepzero.py
$G code/muse_kephalo/01_select.py
$G code/muse_kephalo/02_planted.py
$G code/muse_kephalo/03_measure.py
$G code/muse_kephalo/04_summary.py
$G code/muse_kephalo/05_figures.py
$G code/muse_kephalo/06_make_entry.py
