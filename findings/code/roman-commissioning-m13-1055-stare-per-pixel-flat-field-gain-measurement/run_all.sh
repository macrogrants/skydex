#!/bin/sh
# muse_m13flatpix run_all - commands in order (RULES.md). Each compute step waits
# while 1-min load >= 40 (never starts >= 48), 1 worker, nice/ionice, threads=1.
set -e
cd "$(dirname "$0")/../.."
echo "== 01_manifest"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/01_manifest.py
echo "== 00_pilot"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/00_pilot.py
echo "== 02_measure"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/02_measure.py
echo "== 03_analyze"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/03_analyze.py
echo "== 04_planted"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/04_planted.py
echo "== 05_pixelcheck"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/05_pixelcheck.py
echo "== 06_figs"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/06_figs.py
echo "== 07_make_entry"; sh code/muse_m13flatpix/run_gated.sh code/muse_m13flatpix/07_make_entry.py
echo "ALL DONE"
