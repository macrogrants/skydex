#!/bin/sh
# muse_fgstars gated chain: 1 worker, load gate before EACH step.
# Start a step only while 1-min load <27; never start at >=32.
set -e
# Run from the project root.
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" 'BEGIN{print (l<27)?1:0}')
    if [ "$OK" = "1" ]; then echo "[gate] load $L <27: starting $1"; return 0; fi
    echo "[gate] load $L >=27: waiting 30s before $1"
    sleep 30
  done
}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 00_canary 01_audit 02_gaia_census 03_match 03b_r2g 04_tables_figs 05_entry; do
  gate "$s"
  nice -n 19 ionice -c3 .venv/bin/python "code/muse_fgstars/$s.py"
  ps -o pid,pcpu,nlwp,args 2>/dev/null | grep -E "muse_fgstars" | grep -v grep || true
done
echo "ALL DONE"
