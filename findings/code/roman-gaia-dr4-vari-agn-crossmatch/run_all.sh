#!/bin/zsh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 01_tap.py 02_match.py 03_known.py 04_figs.py 05_make_draft.py; do
  load=$(cut -d" " -f1 /proc/loadavg)
  echo "load1=$load before $s"
  awk -v l="$load" "BEGIN{exit !(l<27)}" || { echo "load gate >=27 abort $s"; exit 1; }
  nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4agnvar/$s
done
