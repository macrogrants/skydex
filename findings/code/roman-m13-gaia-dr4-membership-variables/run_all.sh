#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
L=$(cut -d" " -f1 /proc/loadavg); awk "BEGIN{exit !($L<27)}" || { echo "load gate fail $L"; exit 1; }
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/00_audit.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/01_inventory.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/02_query.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/03_match.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/04_dispose.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/05_pixel_lc.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/06_figs_tables.py
nice -n 19 ionice -c3 $P code/muse_gaiadr4m13/07_draft.py
