#!/bin/sh
# muse_1061skyflat run_all.sh - commands in order (RULES.md deliverables).
# Each compute step is gated by run_gated.sh (wait while 1-min load >= 40,
# never start >= 48, nice -n 19 ionice -c3, thread vars = 1).
set -e
cd "$(dirname "$0")/../.." || exit 1   # project root
echo "== 01_manifest"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/01_manifest.py
echo "== 02_measure (new L2 frames, range reads only)"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/02_measure.py
echo "== 03_analyze (frozen statistics + controls)"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/03_analyze.py
echo "== 04_planted (injection recovery)"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/04_planted.py
echo "== 07_pixelcheck (finalist pixel verification)"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/07_pixelcheck.py
echo "== 05_figs"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/05_figs.py
echo "== 06_make_entry"; sh code/muse_1061skyflat/run_gated.sh code/muse_1061skyflat/06_make_entry.py
echo "run_all done; figures in work/muse_1061skyflat/ are size-checked, coordinator views via scp"
