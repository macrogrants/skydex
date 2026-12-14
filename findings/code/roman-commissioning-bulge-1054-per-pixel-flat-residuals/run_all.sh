#!/bin/sh
# muse_bulgeflatpix chain (RULES frozen 2026-12-14). Each step starts
# through the load gate (wait >=40, never >=48), 1 worker.
set -e
cd "$(dirname "$0")/../.."
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/00_pilot.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/01_measure.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/01b_shiftcontrols.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/02_analyze.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/03_planted.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/04_pixelcheck.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/05_figs.py
sh code/muse_bulgeflatpix/run_gated.sh code/muse_bulgeflatpix/06_make_entry.py
echo "ALL DONE"
