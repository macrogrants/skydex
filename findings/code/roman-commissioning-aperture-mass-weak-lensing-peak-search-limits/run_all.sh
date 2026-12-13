#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  n=0
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate ok load $L $(date -u +%H:%M:%S)"; return 0; fi
    n=$((n+1)); if [ $n -gt 180 ]; then echo "load gate timeout load $L" >&2; return 1; fi
    echo "load $L >=27, waiting (try $n)"; sleep 20
  done
}
step() { echo "=== $1 ==="; gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_weakpeak/$1; }
step 01_audit.py
step 02_fetch1049.py
step 03_build_sources.py
step 04_maps.py
step 05_disposition.py
step 05b_pixels.py
step 06_figures.py
step 07_tables.py
step 08_make_entry.py
echo DONE
