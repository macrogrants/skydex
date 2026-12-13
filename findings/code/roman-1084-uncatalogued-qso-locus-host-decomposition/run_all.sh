#!/bin/sh
# muse_qsohosts: gated 1-worker chain. Each numeric step is launched only while 1-min load <27.
set -e
cd the project root
gate_run() {
  while :; do
    L=$(awk '{print $1}' /proc/loadavg)
    A=${L%%.*}
    if [ "$A" -lt 27 ]; then break; fi
    echo "gate: load $L >=27, waiting"
    sleep 20
  done
  env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 19 ionice -c3 .venv/bin/python "$1"
}
gate_run code/muse_qsohosts/00_sample.py
gate_run code/muse_qsohosts/01_measure.py
gate_run code/muse_qsohosts/02_planted.py
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 19 ionice -c3 .venv/bin/python code/muse_qsohosts/03_figures.py
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 19 ionice -c3 .venv/bin/python code/muse_qsohosts/04_make_entry.py
