#!/bin/bash
# muse_clusterrich: richness of wave-1 matched clusters. 1 worker; caller checks 1-min load <35 before launch.
set -e
cd "$(dirname "$0")/../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(cut -d' ' -f1 /proc/loadavg)
echo "load1=$L (gate: start only below 35)"
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterrich/01_richness.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterrich/02_pixel_centres.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterrich/03_skydex_check.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_clusterrich/04_make_entry.py
