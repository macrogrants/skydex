#!/bin/sh
# muse_coverage: rebuild all tables/figure/draft from data/index/keys.tsv (see RULES.md).
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/01_count_keys.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/02_crosscheck.py
sh code/muse_coverage/03_second_method.sh
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/04_wcs_sample.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/05_report.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/06_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_coverage/07_draft.py
