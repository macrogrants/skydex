#!/bin/sh
set -e
# Run from project root. Each compute step goes through gated_run.sh (load<27, 1 worker, nice/ionice, threads=1).
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/01_select.py
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/02_measure.py
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/02b_planted.py
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/03_analyse.py
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/04_fig.py
code/muse_satbleed/gated_run.sh .venv/bin/python code/muse_satbleed/05_build_entry.py
