#!/bin/sh
# muse_lmcebls chain (kurn only, 1 worker). Load gate: start a worker only
# while 1-min load < 40; wait while >= 40; NEVER start at >= 48.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
gate() {
  while :; do
    L=$(cut -d' ' -f1 /proc/loadavg)
    if awk -v l="$L" 'BEGIN{exit !(l >= 40)}'; then
      echo "load gate: 1-min load $L >= 40, waiting (never start >=48)" >&2
      sleep 20
    else
      break
    fi
  done
}
run() {
  gate
  echo "START $*  load=$(cut -d' ' -f1 /proc/loadavg)" >&2
  nice -n 19 ionice -c3 "$PY" "$@"
}
run code/muse_lmcebls/00_audit.py
run code/muse_lmcebls/01_bls.py
run code/muse_lmcebls/02_scramble.py
run code/muse_lmcebls/03_inject.py
run code/muse_lmcebls/04_pixel.py
run code/muse_lmcebls/05_known.py
run code/muse_lmcebls/05b_diag.py
run code/muse_lmcebls/06_figs_entry.py
echo "ALL DONE muse_lmcebls"
