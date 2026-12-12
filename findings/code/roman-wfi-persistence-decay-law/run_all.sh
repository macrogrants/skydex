#!/bin/sh
set -e
# Run from project root. Each compute step goes through gated_run.sh (load<26, 1 worker, nice/ionice, threads=1).
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/01_select.py
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/02_measure.py
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/02b_planted.py
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/03_fit.py
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/04_extra.py
code/muse_persistence/gated_run.sh .venv/bin/python code/muse_persistence/05_fig.py
