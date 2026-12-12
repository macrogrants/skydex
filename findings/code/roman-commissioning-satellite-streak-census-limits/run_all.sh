#!/bin/sh
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { while :; do L=$(cut -d' ' -f1 /proc/loadavg 2>/dev/null || echo 99); OK=$(awk -v l="$L" 'BEGIN{print (l<27)?1:0}'); if [ "$OK" = "1" ]; then return 0; fi; echo "[gate] load $L >=27 waiting $(date -u +%H:%M:%S)"; sleep 20; done; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/01_inventory.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/02_search.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/03_verify.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/04_inject.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/05_summary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_satstreak/06_build_entry.py
echo DONE $(date -u +%H:%M:%S)
