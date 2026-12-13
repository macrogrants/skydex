#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
# muse_bddvar pipeline (frozen RULES.md 2026-12-13 precedes 02_screen)
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/00_locus.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/00b_locus2.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/01_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/02_screen.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/03_vet.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/04_figures_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bddvar/05_make_entry.py
