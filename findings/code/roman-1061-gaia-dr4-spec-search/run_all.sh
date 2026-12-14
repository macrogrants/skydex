#!/bin/sh
# muse_gaiadr41061spec chain (kurn only, 1 worker). Load gate before every step:
# start only while 1-min load <40, never at >=48.
set -e
cd "$(dirname "$0")/../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  while :; do
    L=$(cut -d' ' -f1 /proc/loadavg)
    OK=$(awk -v l="$L" 'BEGIN{print (l<40)?1:0}')
    if [ "$OK" = "1" ]; then break; fi
    echo "[gate] 1-min load $L >= 40: waiting (never start at >=48)" >&2
    sleep 20
  done
}
step() {
  echo "=== STEP $1 ===" >&2
  gate
  nice -n 19 ionice -c3 .venv/bin/python "code/muse_gaiadr41061spec/$1"
}
step 01_inventory_canary.py
step 02_tiles.py
step 03_classify_match.py
step 04_known_checks.py
step 05_figs_entry.py
echo "CHAIN DONE" >&2
