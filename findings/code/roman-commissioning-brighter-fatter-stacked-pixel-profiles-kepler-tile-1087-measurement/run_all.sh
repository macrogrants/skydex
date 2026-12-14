#!/bin/bash
# muse_kepbfpixel pipeline (see RULES.md in the bundle). Each step gated:
# launched only while 1-min load < 40 (never at >= 48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env. Run from project root on kurn.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_kepbfpixel/gated_run.py .venv/bin/python"
$G code/muse_kepbfpixel/01_audit.py
$G code/muse_kepbfpixel/02_planted.py
$G code/muse_kepbfpixel/03_measure.py
$G code/muse_kepbfpixel/04_analysis.py
$G code/muse_kepbfpixel/05_figures.py
$G code/muse_kepbfpixel/06_summary.py
echo "ALL_DONE: outputs in work/muse_kepbfpixel; draft in skydex/muse_kepbfpixel"
