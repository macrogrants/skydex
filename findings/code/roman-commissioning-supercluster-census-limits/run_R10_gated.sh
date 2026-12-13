#!/bin/bash
# Sensitivity scale R=10 arcmin (RULES Amendment A1): 1 worker, load<27 gate per step.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_R=10.0 SC_SUFFIX=_R10
PY=.venv/bin/python
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate open load=$L $(date -u +%H:%M:%S)" >> work/muse_superclusters/chain_R10.log; return 0; fi
    echo "gate closed load=$L waiting $(date -u +%H:%M:%S)" >> work/muse_superclusters/chain_R10.log
    sleep 30
  done
}
runstep() { echo "STEP: $*" >> work/muse_superclusters/chain_R10.log; gate; nice -n 19 ionice -c3 $PY "$@" >> work/muse_superclusters/chain_R10.log 2>&1; }
for prog in 1049 1062 1084; do runstep code/muse_superclusters/01_census.py $prog; done
for prog in 1049 1062 1084; do runstep code/muse_superclusters/02_controls.py $prog; done
runstep code/muse_superclusters/04_planted.py
runstep code/muse_superclusters/05_inventory.py
echo "ALL DONE R10" >> work/muse_superclusters/chain_R10.log
