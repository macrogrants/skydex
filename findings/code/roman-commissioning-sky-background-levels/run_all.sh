#!/bin/zsh
# muse_skybg run order. Worker step is gated (exits 75 without launching if load >= 27).
set -e
cd $(dirname "$0")/../.. || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_skybg/01_manifest.py
nice -n 19 ionice -c3 zsh code/muse_skybg/run_gated.sh
nice -n 19 ionice -c3 .venv/bin/python code/muse_skybg/05_unit_check.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_skybg/03_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_skybg/04_make_entry.py
