#!/bin/sh
# muse_gaiadr4lmcpm gated sequential chain: 1 worker, load<27 checked before each step, never >=32.
# usage from project root: sh code/muse_gaiadr4lmcpm/run_all.sh
set -e
cd "$(dirname "$0")/../.."
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  BAD=$(awk -v l="$L" 'BEGIN{print (l>=27)}')
  if [ "$BAD" = "1" ]; then echo "load $L >=27: waiting (gate)"; sleep 20; gate; fi
  echo "load $L <27: launching $1"
}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 00_stepzero.py 01_tap_inventory.py 02_tap_cone.py 03_bulk_outliers.py 04_simbad_verdicts.py 05_fig_tables.py 06_entry.py; do
  gate "$s"
  nice -n 19 ionice -c3 .venv/bin/python "code/muse_gaiadr4lmcpm/$s"
done
echo "ALL DONE muse_gaiadr4lmcpm"
