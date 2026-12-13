#!/bin/sh
# muse_dualagn rebuild chain from the project root. Frozen rules: work/muse_dualagn/RULES.md
# Parents (highz masters, qsolocus results, qsopair parents) are read-only inputs, not rebuilt.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/01_build.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/02_pairs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/02b_controls.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/04_known.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/06_dispositions.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/05_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_dualagn/07_make_entry.py
