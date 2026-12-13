#!/bin/sh
# muse_bulgerrl Amendment-A3 rerun: harmonic stages, injections, known, pixel, entry.
# 1 worker, nice/ionice, threads=1, load<27 gate before each step. See RULES.md Amendment A3.
set -e
cd "./../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l < 27) ? 1 : 0}")
    if [ "$OK" = "1" ]; then echo "[gate] load $L <27: $*"; return 0; fi
    echo "[gate] load $L >=27, waiting: $*"; sleep 20
  done
}
run() { gate "$*"; nice -n 19 ionice -c3 .venv/bin/python "$@"; }
run code/muse_bulgerrl/04_harmonic.py --mode scrambled
run code/muse_bulgerrl/04_harmonic.py --mode real
run code/muse_bulgerrl/06_inject.py
run code/muse_bulgerrl/05_known.py
run code/muse_bulgerrl/07_pixel.py
run code/muse_bulgerrl/08_figs_entry.py
echo "ALL DONE (amended rerun)"
