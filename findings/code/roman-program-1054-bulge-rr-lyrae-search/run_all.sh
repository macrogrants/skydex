#!/bin/sh
# muse_bulgerrl gated chain: 1 worker, nice/ionice, threads=1, load<27 gate before each step.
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
for F in 0 1 2 3 4 5; do run code/muse_bulgerrl/01_build.py --field $F; done
for F in 0 1 2 3 4 5; do run code/muse_bulgerrl/02_screen.py --field $F --mode scrambled; done
run code/muse_bulgerrl/03_threshold.py
for F in 0 1 2 3 4 5; do run code/muse_bulgerrl/02_screen.py --field $F --mode real; done
run code/muse_bulgerrl/04_harmonic.py --mode scrambled
run code/muse_bulgerrl/04_harmonic.py --mode real
run code/muse_bulgerrl/06_inject.py
run code/muse_bulgerrl/05_known.py
run code/muse_bulgerrl/07_pixel.py
run code/muse_bulgerrl/08_figs_entry.py
echo "ALL DONE"
