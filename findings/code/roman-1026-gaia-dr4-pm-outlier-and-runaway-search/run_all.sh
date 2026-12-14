#!/bin/bash
# muse_gaiadr41026pm gated pipeline. Gate before every compute step:
# wait while load>=40, never start at >=48. 1 worker (sequential steps).
set -u
# run from project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){
  while :; do L=$(awk "{print \$1}" /proc/loadavg); echo "load=$L gate check $(date -u +%H:%M:%SZ) for $1";
    awk -v l="$L" "BEGIN{exit !(l>=48)}" && { echo "LOAD>=48 never-start $L - aborting $1"; exit 9; }
    awk -v l="$L" "BEGIN{exit !(l>=40)}" || break; sleep 20; done
}
runstep(){ gate "$1"; shift; nice -n 19 ionice -c3 "$@"; echo "rc=$? for last step"; }
runstep 01 .venv/bin/python code/muse_gaiadr41026pm/01_inventory.py
runstep 02 .venv/bin/python code/muse_gaiadr41026pm/02_query.py
runstep 03 .venv/bin/python code/muse_gaiadr41026pm/03_match.py
runstep 04 .venv/bin/python code/muse_gaiadr41026pm/04_pixel.py
runstep 05 .venv/bin/python code/muse_gaiadr41026pm/05_cones.py
runstep 06 .venv/bin/python code/muse_gaiadr41026pm/06_make_entry.py
