#!/bin/bash
# muse_m13bfpixel pipeline (see RULES.md in the bundle). Each step gated:
# launched only while 1-min load < 40 (never at >= 48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env. Run from project root on kurn.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_m13bfpixel/gated_run.py .venv/bin/python"
$G code/muse_m13bfpixel/01_audit.py
$G code/muse_m13bfpixel/02_planted.py
$G code/muse_m13bfpixel/03_measure.py
$G code/muse_m13bfpixel/04_analysis.py
$G code/muse_m13bfpixel/05_figures.py
$G code/muse_m13bfpixel/06_summary.py
echo "ALL_DONE: outputs in work/muse_m13bfpixel; draft in skydex/muse_m13bfpixel"
