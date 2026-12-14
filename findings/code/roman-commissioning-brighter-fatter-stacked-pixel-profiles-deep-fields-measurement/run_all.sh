#!/bin/bash
# muse_bfpixelstacksdeep pipeline (see RULES.md in the bundle). Each step gated:
# launched only while 1-min load < 40 (never at >= 48), 1 worker,
# nice -n 19 ionice -c3, single-threaded numeric env. Run from project root on kurn.
set -e
cd "$(dirname "$0")/../.."
G=".venv/bin/python code/muse_bfpixelstacksdeep/gated_run.py .venv/bin/python"
$G code/muse_bfpixelstacksdeep/01_audit.py
$G code/muse_bfpixelstacksdeep/02_planted.py
$G code/muse_bfpixelstacksdeep/03_measure.py
$G code/muse_bfpixelstacksdeep/04_analysis.py
$G code/muse_bfpixelstacksdeep/05_figures.py
$G code/muse_bfpixelstacksdeep/06_summary.py
echo "ALL_DONE: outputs in work/muse_bfpixelstacksdeep; draft in skydex/muse_bfpixelstacksdeep"
