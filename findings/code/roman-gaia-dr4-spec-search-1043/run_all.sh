#!/bin/sh
# muse_gaiadr41043spec chain. 1 worker; each step gates itself (wait load>=40, never>=48).
# Run from project root on kurn: sh code/muse_gaiadr41043spec/run_all.sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
run() { echo "STEP $1 $(date -u +%FT%TZ)"; nice -n 19 ionice -c3 .venv/bin/python "$1"; echo "STEP $1 rc=$?"; }
run code/muse_gaiadr41043spec/00_audit.py
run code/muse_gaiadr41043spec/01_inventory.py
# 02 aborts rc=3 on endpoint FAIL (NOT CHECKED path); allow chain to continue to 06 in that case only
if nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr41043spec/02_tiles.py; then echo "02 rc=0"; else echo "02 rc=$? (NOT CHECKED path continues to 06)"; fi
if [ -f work/muse_gaiadr41043spec/endpoint_verdict.txt ] && grep -q "^PASS" work/muse_gaiadr41043spec/endpoint_verdict.txt; then
  run code/muse_gaiadr41043spec/03_match.py
  run code/muse_gaiadr41043spec/04_planted.py
  run code/muse_gaiadr41043spec/05_pixel.py
fi
run code/muse_gaiadr41043spec/06_figs_entry.py
echo "CHAIN_DONE $(date -u +%FT%TZ)"
