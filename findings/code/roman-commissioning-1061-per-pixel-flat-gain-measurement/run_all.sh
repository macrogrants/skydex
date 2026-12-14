#!/bin/sh
# muse_1061flatpix run_all: frozen pipeline order (RULES.md). Each step
# is gated (run_gated.sh: start only at 1-min load < 40, never >= 48;
# exit 99 means relaunch that step later). No step skipped on failure.
set -e
cd "$(dirname "$0")/../.."
A=code/muse_1061flatpix
sh $A/run_gated.sh $A/00_pilot.py
sh $A/run_gated.sh $A/01_manifest.py
sh $A/run_gated.sh $A/02_measure.py
sh $A/run_gated.sh $A/03_analyze.py
sh $A/run_gated.sh $A/04_planted.py
sh $A/run_gated.sh $A/05_pixelcheck.py
sh $A/run_gated.sh $A/06_figs.py
sh $A/run_gated.sh $A/07_make_entry.py
echo "run_all complete"
