#!/bin/sh
# muse_1043flatpix chain (RULES frozen 2026-12-14). Each step starts
# through the load gate (wait >=40, never >=48), 1 worker.
set -e
cd "$(dirname "$0")/../.."
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/00_pilot.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/01_measure.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/02_analyze.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/03_planted.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/04_pixelcheck.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/05_figs.py
sh code/muse_1043flatpix/run_gated.sh code/muse_1043flatpix/06_make_entry.py
echo "ALL DONE"
