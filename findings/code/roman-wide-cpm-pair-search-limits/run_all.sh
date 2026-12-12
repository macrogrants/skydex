#!/bin/sh
set -e
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/01_consolidate.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/02_pairs.py primary
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/02_pairs.py secondary
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/02_pairs.py bulk
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/03_gaia.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/04_checks.py || true
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/04b_simbad.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/05_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_widepairs/06_make_entry.py
