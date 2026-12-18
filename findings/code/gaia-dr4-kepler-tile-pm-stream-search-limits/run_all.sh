#!/bin/bash
# muse_gaiadr4kepstreams pipeline; run from the project root.
# Gates (task brief): 1 worker; start a step only while 1-min load <40,
# never start at >=48. Each step is launched singly under nice/ionice with
# single-threaded numeric libraries. If a gate refuses, rerun run_all.sh
# from that step (cached outputs make completed steps cheap to skip by
# editing STEP list below, or just rerun: 00 refetches nothing bulk,
# searches rerun identically).
set -e
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
C=code/muse_gaiadr4kepstreams

gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l < 40) ? 1 : 0}')
  if [ "$OK" != "1" ]; then
    echo "GATE REFUSE step $1 load $L (>=40; never start >=48)" >&2
    exit 1
  fi
  echo "gate ok step $1 load $L"
}

run() {
  gate "$1"
  shift
  nice -n 19 ionice -c3 "$@"
}

run 00_stepzero "$PY" $C/00_stepzero.py > work/muse_gaiadr4kepstreams/00_stepzero.log 2>&1
run 01_real "$PY" $C/01_search.py real > work/muse_gaiadr4kepstreams/search_real.log 2>&1
for k in 0 1 2 3 4; do
  run 01_shuffle$k "$PY" $C/01_search.py shuffle$k > work/muse_gaiadr4kepstreams/search_shuffle$k.log 2>&1
done
run 03_inject "$PY" $C/03_inject.py > work/muse_gaiadr4kepstreams/03_inject.log 2>&1
run 01_inject "$PY" $C/01_search.py inject > work/muse_gaiadr4kepstreams/search_inject.log 2>&1
run 02_peaks_qc "$PY" $C/02_peaks_qc.py > work/muse_gaiadr4kepstreams/02_peaks_qc.log 2>&1
run 04_checks "$PY" $C/04_checks.py > work/muse_gaiadr4kepstreams/04_checks.log 2>&1
run 04b_samewindow "$PY" $C/04b_samewindow.py > work/muse_gaiadr4kepstreams/04b_samewindow.log 2>&1
run 05_figs "$PY" $C/05_figs.py > work/muse_gaiadr4kepstreams/05_figs.log 2>&1
run 06_make_entry "$PY" $C/06_make_entry.py > work/muse_gaiadr4kepstreams/06_make_entry.log 2>&1
echo "ALL DONE"
