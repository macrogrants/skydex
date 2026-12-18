#!/bin/bash
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 01_tap.py 02_match.py 03_known.py 06_pixel.py 04_figs.py 05_entry.py; do
  while true; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l>=48)?0:(l<40)}")
    if [ "$OK" = "1" ]; then echo "[gate] load $L start $s"; break; fi
    echo "[gate] load $L wait $s"; sleep 20
  done
  nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr41007qso/$s
done
echo "RUN_ALL_DONE"
