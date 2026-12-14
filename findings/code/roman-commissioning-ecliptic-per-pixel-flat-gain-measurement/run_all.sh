#!/bin/sh
# muse_eclipticflatpix chain (RULES frozen 2026-12-14). Each step starts
# through the load gate (wait >=40, never >=48), 1 worker.
set -e
cd "$(dirname "$0")/../.."
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/00_pilot.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/01_measure.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/02_analyze.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/03_planted.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/04_pixelcheck.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/05_figs.py
sh code/muse_eclipticflatpix/run_gated.sh code/muse_eclipticflatpix/06_make_entry.py
echo "ALL DONE"
