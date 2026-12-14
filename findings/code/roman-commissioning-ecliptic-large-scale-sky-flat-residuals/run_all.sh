#!/bin/sh
# muse_eclipticskyflat run_all.sh - commands in order (RULES.md).
set -e
cd "$(dirname "$0")/../.." || exit 1
echo "== 01_manifest"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/01_manifest.py
echo "== 00_pilot (mechanics)"
sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/00_pilot.py
echo "== 02_measure (L2 range reads only)"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/02_measure.py
echo "== 03_analyze (frozen statistics + controls)"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/03_analyze.py
echo "== 04_planted"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/04_planted.py
echo "== 07_pixelcheck"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/07_pixelcheck.py
echo "== 05_figs"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/05_figs.py
echo "== 06_make_entry"; sh code/muse_eclipticskyflat/run_gated.sh code/muse_eclipticskyflat/06_make_entry.py
echo "run_all done; figures NOT viewed by text-only agent (coordinator views)"
