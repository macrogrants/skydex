#!/bin/bash
# muse_lmcbar: run from project root. 1 worker, nice/ionice, threads=1, load gate <27 start / >=32 never.
set -e
cd "$(dirname "$0")/../.."
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l<27)}')
  if [ "$OK" != "1" ]; then echo "load gate: 1-min load $L is not <27; not starting $1" >&2; exit 1; fi
}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 00_stepzero 01_census 01b_matched 02_fig 03_entry; do
  gate $s
  nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcbar/$s.py
done
echo "DONE run_all muse_lmcbar"
