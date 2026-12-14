#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
gate() { L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L gate<40"; awk -v l="$L" 'BEGIN{exit !(l<40)}' || { echo "load >=40, not starting (rerun to resume; caches make this cheap)"; exit 3; }; }
run() { gate; nice -n 19 ionice -c3 $P "$1"; }
# A2 order: sample + gaia_source union (ESA or cached fallback) + match first; ESA canary gates AP-XP use (01 before 04).
run code/muse_gaiadr41007xp/00_sample.py
run code/muse_gaiadr41007xp/02_gaia_fetch.py
run code/muse_gaiadr41007xp/03_match.py
run code/muse_gaiadr41007xp/01_canary.py
run code/muse_gaiadr41007xp/04_fetch_apxp.py
run code/muse_gaiadr41007xp/05_classify.py
run code/muse_gaiadr41007xp/06_controls.py
run code/muse_gaiadr41007xp/07_dedupe.py
run code/muse_gaiadr41007xp/08_pixel.py
run code/muse_gaiadr41007xp/08b_skydex.py
run code/muse_gaiadr41007xp/09_known.py
run code/muse_gaiadr41007xp/10_figs_entry.py
echo RUN_ALL_DONE
