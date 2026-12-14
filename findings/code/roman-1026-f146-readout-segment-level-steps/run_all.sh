#!/bin/sh
# muse_1026gain run_all: frozen pipeline order (RULES.md 2026-12-14T15:58Z).
# Each compute step is gated (run_gated.sh: wait at load>=40, never >=48;
# exit 99 means relaunch that step later). set -e: no step skipped on failure.
set -e
cd "$(dirname "$0")/../.."
A=code/muse_1026gain
sh $A/run_gated.sh $A/00_audit.py
sh $A/run_gated.sh $A/00_pilot.py
sh $A/run_gated.sh $A/01_census.py
sh $A/run_gated.sh $A/02_planted_grid.py
sh $A/run_gated.sh $A/03_pixel.py
sh $A/run_gated.sh $A/04_summary.py
sh $A/run_gated.sh $A/05_figs.py
sh $A/run_gated.sh $A/06_make_entry.py
echo "run_all complete"
