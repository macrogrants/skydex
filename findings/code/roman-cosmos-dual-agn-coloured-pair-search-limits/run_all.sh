#!/bin/sh
# muse_dualagncosm rebuild chain from the project root. Frozen rules: work/muse_dualagncosm/RULES.md
# Parent (redcompact sample_1049), qsolocus funnel, qsopair parents are read-only inputs, not rebuilt.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
LOAD=$(cut -d' ' -f1 /proc/loadavg); echo "1-min load $LOAD (gate <27 before each worker; this chain is sequential)"
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/01_build.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/02_pairs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/04_known.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/06_dispositions.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/05_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagncosm/07_make_entry.py
