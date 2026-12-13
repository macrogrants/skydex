#!/bin/sh
# Gated chain for muse_gaiadr4ecliptic: 1 worker, load<27 to start each step, never >=32.
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || true
# run from project root when invoked as sh code/muse_gaiadr4ecliptic/run_all.sh
gate() {
  L=$(cut -d" " -f1 /proc/loadavg)
  if [ $(echo "$L >= 32" | bc) -eq 1 ]; then echo "load $L >= 32: refusing to start $1" >&2; exit 1; fi
  while [ $(echo "$L >= 27" | bc) -eq 1 ]; do echo "load $L >=27: waiting for $1" >&2; sleep 20; L=$(cut -d" " -f1 /proc/loadavg); done
  echo "gate ok load=$L for $1"
}
run() { gate "$1"; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 19 ionice -c3 .venv/bin/python "$1"; }
run code/muse_gaiadr4ecliptic/00_audit.py
run code/muse_gaiadr4ecliptic/01_inventory.py
run code/muse_gaiadr4ecliptic/02_cones.py
run code/muse_gaiadr4ecliptic/03_build303.py
run code/muse_gaiadr4ecliptic/04_roman_samples.py
run code/muse_gaiadr4ecliptic/05_match.py
run code/muse_gaiadr4ecliptic/06_vari.py
run code/muse_gaiadr4ecliptic/07_assemble.py
run code/muse_gaiadr4ecliptic/07b_pixels.py
run code/muse_gaiadr4ecliptic/08_disposition.py
run code/muse_gaiadr4ecliptic/09_figs.py
run code/muse_gaiadr4ecliptic/10_entry.py
echo "ALL DONE"
