#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
N="nice -n 19 ionice -c3"
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; LI=${L%%.*}; if [ "$LI" -ge 27 ]; then echo "LOAD GATE >=27 not starting"; exit 3; fi; }
gate; $N $PY code/muse_lmcrrlyr/00_calibrate.py > work/muse_lmcrrlyr/results/00_calibrate.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/01_threshold.py > work/muse_lmcrrlyr/results/01_threshold.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/02_search.py > work/muse_lmcrrlyr/results/02_search.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/04_select.py > work/muse_lmcrrlyr/results/04_select.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/03_inject.py > work/muse_lmcrrlyr/results/03_inject.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/05_known.py > work/muse_lmcrrlyr/results/05_known.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/06_pixel.py > work/muse_lmcrrlyr/results/06_pixel.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/07_summary_figs.py > work/muse_lmcrrlyr/results/07_summary.log 2>&1
gate; $N $PY code/muse_lmcrrlyr/08_make_entry.py > work/muse_lmcrrlyr/results/08_entry.log 2>&1
echo done
