#!/bin/bash
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
mkdir -p work/muse_voidgal
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate open load=$L $(date -u +%H:%M:%S)" >> work/muse_voidgal/chain.log; return 0; fi
    echo "gate closed load=$L waiting $(date -u +%H:%M:%S)" >> work/muse_voidgal/chain.log
    sleep 30
  done
}
runstep() { echo "STEP: $*" >> work/muse_voidgal/chain.log; gate; nice -n 19 ionice -c3 $PY "$@" >> work/muse_voidgal/chain.log 2>&1; }
runstep code/muse_voidgal/01_build.py
runstep code/muse_voidgal/02_stats.py
runstep code/muse_voidgal/02b_corrected.py
runstep code/muse_voidgal/03_figs.py
runstep code/muse_voidgal/04_checks.py
runstep code/muse_voidgal/05_summary.py
runstep code/muse_voidgal/06_draft.py
echo "ALL DONE" >> work/muse_voidgal/chain.log
