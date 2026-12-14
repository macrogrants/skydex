#!/bin/sh
# muse_1007gain run_all: frozen pipeline order (RULES.md). Each compute step is
# gated (run_gated.sh: start only at 1-min load < 40, never >= 48; exit 99
# means "relaunch this step later"). No step is skipped on failure (set -e).
set -e
cd "$(dirname "$0")/../.."
A=code/muse_1007gain

# Stage 0: pilot (mechanics; must PASS before the census)
sh $A/run_gated.sh $A/00_pilot.py

# Stage A: grid census (100% reuse, no network)
sh $A/run_gated.sh $A/01_census.py

# Stage A planted recovery (must PASS before any claim)
sh $A/run_gated.sh $A/02_planted_grid.py

# Stage B: pixel verification + fake boundaries + plants (network; in-memory only)
sh $A/run_gated.sh $A/03_pixel.py

# Summary tables + figures (figures viewed by the agent via transferred copies)
sh $A/run_gated.sh $A/04_summary.py

# Draft entry
sh $A/run_gated.sh $A/05_make_entry.py

echo "run_all complete"
