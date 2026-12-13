#!/bin/sh
# muse_compactgroups rebuild chain from the project root. Frozen rules: work/muse_compactgroups/RULES.md
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/01_verify.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/02_groups.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/02b_secondary.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/03b_zoom.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/03c_verdicts.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/04_summary.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/05_checks.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/07_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_compactgroups/06_draft.py
