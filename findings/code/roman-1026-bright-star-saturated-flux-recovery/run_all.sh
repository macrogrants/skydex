#!/bin/sh
# Gated sequential chain: 1 worker, start each only while 1-min load <40, never >=48.
set -e
cd "$(dirname "$0")/../.."
gate() {
  if [ -r /proc/loadavg ]; then L=$(cut -d" " -f1 /proc/loadavg);
  else L=$(sysctl -n vm.loadavg | awk '{print $2}'); fi
  BAD=$(awk -v l="$L" 'BEGIN{print (l>=40)}')
  if [ "$BAD" = "1" ]; then echo "load gate hold: $L (>=40; never start at >=48)" >&2; exit 3; fi
  echo "load gate ok: $L"
}
run() {
  gate
  if command -v ionice >/dev/null 2>&1; then
    nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1"
  else
    nice -n 19 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1"
  fi
}
run code/muse_1026brightflux/00_gaia.py
run code/muse_1026brightflux/01_plantedtest.py
run code/muse_1026brightflux/02_l2growth.py
run code/muse_1026brightflux/02b_retry.py
run code/muse_1026brightflux/02c_remeasure.py
run code/muse_1026brightflux/03_ratios.py
run code/muse_1026brightflux/04_fig_entry.py
