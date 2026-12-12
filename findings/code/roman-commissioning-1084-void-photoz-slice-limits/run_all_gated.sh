#!/bin/bash
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate open load=$L $(date -u +%H:%M:%S)" >> work/muse_voidpz/chain.log; return 0; fi
    echo "gate closed load=$L waiting $(date -u +%H:%M:%S)" >> work/muse_voidpz/chain.log
    sleep 30
  done
}
runstep() { echo "STEP: $*" >> work/muse_voidpz/chain.log; gate; nice -n 19 ionice -c3 $PY "$@" >> work/muse_voidpz/chain.log 2>&1; }
runstep code/muse_voidpz/01_audit.py
runstep code/muse_voidpz/02_voidpz.py
runstep code/muse_voidpz/03_figs.py
runstep code/muse_voidpz/04_checks.py
runstep code/muse_voidpz/05_summary.py
runstep code/muse_voidpz/06_draft.py
echo "ALL DONE" >> work/muse_voidpz/chain.log
