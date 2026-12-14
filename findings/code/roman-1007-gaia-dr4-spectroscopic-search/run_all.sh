#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
gate() { L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L gate<40 never>=48"; awk -v l="$L" 'BEGIN{exit !(l<40)}' || { echo "load >=40, not starting (rerun to resume; caches make this cheap)"; exit 3; }; awk -v l="$L" 'BEGIN{exit !(l<48)}' || { echo "load >=48, refusing"; exit 4; }; }
run() { gate; nice -n 19 ionice -c3 $P "$1"; }
run code/muse_gaiadr41007spec/00_audit.py
run code/muse_gaiadr41007spec/01_inventory.py
# If inventory canaries failed on both endpoints, 02 still attempts fetches via taplib (which logs NOT CHECKED per tile); 03 then yields empty catalogue and 07 builds the waiter draft. Never trust empties: waiter path is explicit.
run code/muse_gaiadr41007spec/02_fetch.py
run code/muse_gaiadr41007spec/03_match.py
run code/muse_gaiadr41007spec/04_novelty.py
run code/muse_gaiadr41007spec/05_pixel.py
run code/muse_gaiadr41007spec/06_known.py
run code/muse_gaiadr41007spec/07_figs_entry.py
echo RUN_ALL_DONE
