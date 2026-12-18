#!/bin/bash
# muse_gaiadr4m13spec chain (kurn, project root). 1 worker; gate wait>=40 never>=48 before each step.
set -u
cd "$(dirname "$0")/../.." || exit 1
gate(){ while true; do L=$(cut -d' ' -f1 /proc/loadavg); OK=$(awk -v l="$L" 'BEGIN{print (l<40)?1:0}'); if [ "$OK" = 1 ]; then break; fi; if awk -v l="$L" 'BEGIN{exit !(l>=48)}'; then echo "load $L >=48: never start" >&2; fi; sleep 20; done; }
run(){ echo "=== $1 $(date -u +%FT%TZ) load=$(cut -d' ' -f1 /proc/loadavg)"; gate; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1" || exit 1; }
run code/muse_gaiadr4m13spec/00_audit.py
run code/muse_gaiadr4m13spec/01_canary.py
run code/muse_gaiadr4m13spec/02_build.py
run code/muse_gaiadr4m13spec/03_novelty_known.py
run code/muse_gaiadr4m13spec/04_pixel.py
run code/muse_gaiadr4m13spec/05_planted.py
run code/muse_gaiadr4m13spec/06_figs_entry.py
echo DONE $(date -u +%FT%TZ)
