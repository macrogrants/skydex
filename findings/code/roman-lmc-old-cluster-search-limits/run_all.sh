#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
load=$(cut -d" " -f1 /proc/loadavg)
awk -v l="$load" "BEGIN{exit !(l<27)}" || { echo "load $load >= 27 (brief gate; start only <27), not starting"; exit 1; }
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/01_build_sample.py
load=$(cut -d" " -f1 /proc/loadavg); awk -v l="$load" "BEGIN{exit !(l<27)}" || { echo "load $load >= 27, not starting 02"; exit 1; }
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/02_density.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/03_known.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/04_positive_confirm.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/05_cells_previews.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/06a_build_coadd_list.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/06_pixels_coadd.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/10_classify.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/08_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_oldclusters/09_tables.py
