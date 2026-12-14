#!/bin/sh
# muse_1061tracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_1061tracks/gated_run.py"
$G $PY code/muse_1061tracks/01_inventory.py
$G $PY code/muse_1061tracks/02_pilot_planted.py
$G $PY code/muse_1061tracks/03_census.py
$PY code/muse_1061tracks/04_analyze.py
$PY code/muse_1061tracks/05_figures.py
$PY code/muse_1061tracks/06_make_entry.py
echo RUN_ALL_DONE
