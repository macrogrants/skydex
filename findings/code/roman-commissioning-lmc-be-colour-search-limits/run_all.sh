#!/bin/sh
# muse_lmcbe chain. Run from the project root. Every step: 1 worker, nice/ionice,
# single-threaded env; check the 1-min load (<27 to start) before each step.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 00_stepzero 01_simbad 02_build 03_locus 04_select 05_pixel 05b_known 06_figures 07_make_entry 08_bundle; do
  L=$(cut -d" " -f1 /proc/loadavg); echo "load $L before $s"
  awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting $s"; exit 1; }
  nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcbe/$s.py
done
echo "done muse_lmcbe"
