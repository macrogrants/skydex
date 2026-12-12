#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
load=$(cut -d' ' -f1 /proc/loadavg)
awk -v l="$load" 'BEGIN{exit !(l<27)}' || { echo "load $load >= 27, not starting"; exit 1; }
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/01_build_sample.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/02_density.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/03_known.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/05_confirm.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/04_pixels.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/06_previews.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/09_pixel_profiles.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/10_classify.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/07_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcclusters/08_tables.py
