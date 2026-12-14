#!/bin/bash
# muse_darkcensus full chain in order, 1 worker, load gated before each step.
set -e
cd ~/sky
for s in 00_audit.py 01_audit2.py 02_planted.py 03_figs.py 04_make_entry.py; do
  echo "===  ==="
  sh code/muse_darkcensus/run_gated.sh code/muse_darkcensus/
done
echo "ALL DONE"
