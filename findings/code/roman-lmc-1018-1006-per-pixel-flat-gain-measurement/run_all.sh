#!/bin/sh
# muse_lmcflatpix run_all.sh - commands in order (RULES.md deliverables).
# Each compute step is gated by run_gated.sh (load < 40, never >= 48,
# nice -n 19 ionice -c3, thread vars = 1, 1 worker).
set -e
cd "$(dirname "$0")/../.." || exit 1
echo "== 00_manifest"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/00_manifest.py
echo "== 01_stack (L2 range reads only)"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/01_stack.py
echo "== 02_analyze"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/02_analyze.py
echo "== 03_planted"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/03_planted.py
echo "== 03b_planted_commonclip (diagnostic, Amendment P1)"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/03b_planted_commonclip.py
echo "== 04_pixelcheck"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/04_pixelcheck.py
echo "== 05_figs"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/05_figs.py
echo "== 06_make_entry"; sh code/muse_lmcflatpix/run_gated.sh code/muse_lmcflatpix/06_make_entry.py
echo "run_all done"
