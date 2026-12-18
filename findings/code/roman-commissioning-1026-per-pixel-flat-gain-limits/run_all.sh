#!/bin/sh
# muse_1026flatpix run_all.sh - commands in order (RULES.md deliverables).
# Each compute step is gated by run_gated.sh (load < 40, never >= 48,
# nice -n 19 ionice -c3, thread vars = 1, 1 worker).
set -e
cd "$(dirname "$0")/../.." || exit 1
echo "== 00_audit (metadata only)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/00_audit.py
echo "== 01_manifest"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/01_manifest.py
echo "== 00_pilot (mechanics only)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/00_pilot.py
echo "== 01_measure (single-frame per-pixel scatter)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/01_measure.py
echo "== 02_analyze (descriptives + controls summary)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/02_analyze.py
echo "== 03_planted (0.01 RMS white per-pixel injection)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/03_planted.py
echo "== 04_pixelcheck (independent 256-px plane + H64 estimator)"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/04_pixelcheck.py
echo "== 05_figs"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/05_figs.py
echo "== 06_make_entry"; sh code/muse_1026flatpix/run_gated.sh code/muse_1026flatpix/06_make_entry.py
echo "run_all done"
