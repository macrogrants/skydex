#!/bin/sh
# muse_bulgegain run_all.sh - commands in order (RULES.md deliverables).
# Each compute step is gated by run_gated.sh (load < 27, never >= 32,
# nice -n 19 ionice -c3, thread vars = 1, 1 worker).
set -e
cd "$(dirname "$0")/../.." || exit 1
echo "== 00_audit (L2 header metadata only)"; sh code/muse_bulgegain/run_gated.sh code/muse_bulgegain/00_audit.py
echo "== 01_census (frozen segment-step statistics + controls + plants, reused grids)"; sh code/muse_bulgegain/run_gated.sh code/muse_bulgegain/01_census.py
echo "== 02_pixels (frozen subset: exact strips, shifted fake boundaries, pixel plant)"; sh code/muse_bulgegain/run_gated.sh code/muse_bulgegain/02_pixels.py
echo "== 03_figs"; sh code/muse_bulgegain/run_gated.sh code/muse_bulgegain/03_figs.py
echo "== 04_make_entry"; sh code/muse_bulgegain/run_gated.sh code/muse_bulgegain/04_make_entry.py
echo "run_all done"
