#!/bin/sh
# muse_photoz rebuild chain from the project root. Frozen rules: work/muse_photoz/RULES.md
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/01_build.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/02_fit.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/04_checks.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/05_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_photoz/06_draft.py
