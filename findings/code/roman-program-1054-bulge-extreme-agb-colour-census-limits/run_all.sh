#!/bin/sh
# muse_bulgeagb pipeline in order. 1 gated worker: re-check 1-min load before EACH launch; start only <27.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
gate() {
  while :; do
    L=$(cut -d" " -f1 /proc/loadavg)
    OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
    if [ "$OK" = "1" ]; then echo "gate load $L launching: $1"; return 0; fi
    echo "gate load $L >=27, waiting 20s before $1"; sleep 20
  done
}
gate 01_simbad; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/01_simbad.py
# RULES.md frozen 2026-12-13 after 00_stepzero and before 02/03 counting (work/muse_bulgeagb/RULES.md)
gate 02_build; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/02_build.py
gate 03_select; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/03_select.py
gate 04_pixel; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/04_pixel.py
gate 05_disposition; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/05_disposition.py
gate 06_figures; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/06_figures.py
gate 07_make_entry; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/07_make_entry.py
gate 08_bundle; nice -n 19 ionice -c3 $PY code/muse_bulgeagb/08_bundle.py
echo "chain done (00_stepzero already run before RULES freeze)"
