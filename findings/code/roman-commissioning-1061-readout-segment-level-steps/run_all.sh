#!/bin/sh
# muse_1061gain run_all: frozen pipeline order (RULES.md). Each compute step
# is gated (run_gated.sh: start only at 1-min load < 40, never >= 48; exit 99
# means relaunch this step later). No step skipped on failure (set -e).
set -e
cd "$(dirname "$0")/../.."
A=code/muse_1061gain
sh $A/run_gated.sh $A/00_pilot.py
sh $A/run_gated.sh $A/01_census.py
sh $A/run_gated.sh $A/02_planted_grid.py
sh $A/run_gated.sh $A/03_pixel.py
sh $A/run_gated.sh $A/04_summary.py
sh $A/run_gated.sh $A/05_make_entry.py
echo "run_all complete"
