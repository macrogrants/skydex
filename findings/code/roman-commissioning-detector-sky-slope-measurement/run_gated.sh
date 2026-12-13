#!/bin/zsh
# Gated launcher for the single muse_skyslope worker. Launch only while
# 1-min load < 27; launch nothing at >= 27 (and never at >= 32).
cd $(dirname "$0")/../.. || exit 1
load1=$(cut -d' ' -f1 /proc/loadavg)
echo "$(date -u +%FT%TZ) gate load1=$load1"
ok=$(awk -v l="$load1" 'BEGIN{print (l < 27) ? 1 : 0}')
if [ "$ok" != "1" ]; then echo "LOAD GATE CLOSED (load1=$load1 >= 27): not launching worker"; exit 75; fi
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/muse_skyslope/02_measure.py
