#!/bin/zsh
set -e
cd $(dirname "$0")/../.. || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_skyslope/01_manifest.py
nice -n 19 ionice -c3 zsh code/muse_skyslope/run_gated.sh
nice -n 19 ionice -c3 .venv/bin/python code/muse_skyslope/03_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_skyslope/04_plots.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_skyslope/05_make_entry.py
