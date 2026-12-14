#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
gate() {
  n=0
  while :; do
    L=$(cut -d' ' -f1 /proc/loadavg)
    echo "gate load $L (step $1)"
    ok=$(awk -v l="$L" 'BEGIN{print (l>=48)?0:(l>=40)?-1:1}')
    if [ "$ok" = "1" ]; then return 0; fi
    if [ "$ok" = "0" ]; then echo "load $L >=48: never start" >&2; exit 3; fi
    n=$((n+1))
    if [ $n -gt 20 ]; then echo "load still >=40 after 20 waits: exit 3" >&2; exit 3; fi
    sleep 30
  done
}
step() { gate "$1"; nice -n 19 ionice -c3 $P "code/muse_gaiadr4eclipticxp/$1"; }
step 00_sample.py
step 01_canary.py
step 02_gaia_union.py
step 03_match.py
step 04_fetch_apxp.py
step 05_classify.py
step 06_controls.py
step 07_dedupe.py
step 08_pixel.py
step 09_skydex_simbad_ned.py
step 10_figs_entry.py
echo RUN_ALL_DONE
