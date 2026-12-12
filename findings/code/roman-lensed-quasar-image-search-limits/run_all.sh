#!/bin/sh
# muse_lensedqso pipeline in order. Run from project root. Each computing step: load<26 gate
# checked before launch, max 2 workers, nice/ionice, single-threaded libs (set in scripts+env).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
gate() { L=$(cut -d' ' -f1 /proc/loadavg); .venv/bin/python -c "import sys; sys.exit(0 if float(sys.argv[1])<26 else 1)" "$L" || { echo "load $L >= 26, not launching $*"; exit 1; }; }
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/01_build1049.py 0 2 > work/muse_lensedqso/build1049_0.log 2>&1 &
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/01_build1049.py 1 2 > work/muse_lensedqso/build1049_1.log 2>&1 &
wait
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/02_samples.py
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/03_finder.py
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/08_checks.py work/muse_lensedqso/check_positions.csv work/muse_lensedqso/checks 10
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/04_pixel.py
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/04b_pixel_detvisit.py
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/05_inject.py
gate; nice -n 19 ionice -c3 $PY -u code/muse_lensedqso/06_make_entry.py
echo "done; stage with: sh skydex/muse_lensedqso/stage_muse_lensedqso.sh <scratch-checkout>"
