#!/bin/sh
# muse_clusterpairs rebuild chain from the project root. Frozen rules: work/muse_clusterpairs/RULES.md
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/01_verify.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/02_envpairs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/02b_diag1061.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/03b_zoom.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/03c_verdicts.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/04_summary.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/05_checks.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/07_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_clusterpairs/06_draft.py
