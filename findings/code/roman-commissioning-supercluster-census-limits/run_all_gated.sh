#!/bin/bash
# Gated launcher: 1 worker at a time; re-check 1-min load before EACH step.
# Start only if load <27 (this brief); launch nothing at >=27. No foreground sleep loop
# is used interactively by hand - this launcher polls in the background chain.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate open load=$L $(date -u +%H:%M:%S)" >> work/muse_superclusters/chain.log; return 0; fi
    echo "gate closed load=$L waiting $(date -u +%H:%M:%S)" >> work/muse_superclusters/chain.log
    sleep 30
  done
}
runstep() { echo "STEP: $*" >> work/muse_superclusters/chain.log; gate; nice -n 19 ionice -c3 $PY "$@" >> work/muse_superclusters/chain.log 2>&1; }
for prog in 1049 1062 1084; do runstep code/muse_superclusters/01_census.py $prog; done
for prog in 1049 1062 1084; do runstep code/muse_superclusters/02_controls.py $prog; done
runstep code/muse_superclusters/04_planted.py
runstep code/muse_superclusters/05_inventory.py
runstep code/muse_superclusters/03_figs.py
runstep code/muse_superclusters/06_summary.py
runstep code/muse_superclusters/07_draft.py
echo "ALL DONE" >> work/muse_superclusters/chain.log
