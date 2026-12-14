#!/bin/sh
# muse_bulgecrosstalk run_all.sh - commands in order (RULES.md deliverables).
# Each compute step is gated by run_gated.sh (load < 40, never >= 48,
# nice -n 19 ionice -c3, thread vars = 1, 1 worker).
set -e
cd "$(dirname "$0")/../.." || exit 1
echo "== 00_audit (metadata only)"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/00_audit.py
echo "== 01_manifest"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/01_manifest.py
echo "== 02_measure (L2/L4 range reads in memory only)"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/02_measure.py
echo "== 03_fit (per-pair coefficients, gates, controls)"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/03_fit.py
echo "== 04_planted (injection recovery)"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/04_planted.py
echo "== 05_pixelcheck (3x3 aperture verification)"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/05_pixelcheck.py
echo "== 06_figs"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/06_figs.py
echo "== 07_entry"; sh code/muse_bulgecrosstalk/run_gated.sh code/muse_bulgecrosstalk/07_entry.py
echo "run_all done"
