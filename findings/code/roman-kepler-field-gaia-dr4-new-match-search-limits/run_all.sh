#!/bin/sh
# muse_kepgaia4new pipeline. Run from the project root. 1 worker, gated load<35.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(cut -d' ' -f1 /proc/loadavg); echo "load $L"
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/01_sample.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/02_dr4_cones.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/03_match.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/04_candidates.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/05_pixels.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/06_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_kepgaia4new/07_draft.py
