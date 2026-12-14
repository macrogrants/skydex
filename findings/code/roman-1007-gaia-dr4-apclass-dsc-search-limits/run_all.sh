#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load=$L before $1"; awk -v l="$L" 'BEGIN{exit !(l<40)}' || { echo "LOAD GATE STOP load=$L >=40 (never start >=48)"; exit 1; }; }
gate 00_canary; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/00_canary.py
gate 01_fetch; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/01_fetch_apclass.py || true
gate 01b_topup; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/01b_topup.py
gate 02_join; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/02_join.py
gate 03_controls; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/03_controls.py
gate 04_dedupe; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/04_dedupe.py
gate 05_pixel; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/05_pixel.py
gate 06_cones; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/06_cones.py
gate 07_figs; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/07_figs_verdicts.py
gate 08_entry; nice -n 19 ionice -c3 $P code/muse_gaiadr41007apclass/08_entry.py
echo ALL_DONE
