#!/bin/sh
# muse_1007flare chain (run from project root on kurn). 1 worker: sequential steps.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_1007flare/00_audit.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/00b_audit.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/01_build.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/02_screen.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/02b_reshuffle.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/03_pixel_latent.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/04b_hostcheck.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/04_catalogues.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/05b_stamps.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/05_figs_entry.py
nice -n 19 ionice -c3 $PY code/muse_1007flare/06_make_entry.py
