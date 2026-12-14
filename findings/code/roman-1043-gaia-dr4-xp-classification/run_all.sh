#!/bin/sh
# Sequential chain, 1 worker. Each python step gates itself (wait load>=40, abort >=48).
# Run from project root on kurn.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=.venv/bin/python
L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L"
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/00_audit.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/00_sample.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/01_canary.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/02_gaia_tiles.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/03_match.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/04_fetch_apxp.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/05_classify.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/06_controls.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/07_dedupe.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/08_pixel.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/09_known.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/10_planted.py
nice -n 19 ionice -c3 $P code/muse_gaiadr41043xp/11_figs_entry.py
echo "RUN_ALL_DONE"
