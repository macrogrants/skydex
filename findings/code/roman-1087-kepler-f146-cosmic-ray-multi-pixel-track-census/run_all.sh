#!/bin/sh
# muse_keptracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_keptracks/gated_run.py"
$G $PY code/muse_keptracks/01_inventory.py
$G $PY code/muse_keptracks/02_pilot_planted.py
$G $PY code/muse_keptracks/03_census.py
$PY code/muse_keptracks/04_analyze.py
$PY code/muse_keptracks/05_figures.py
$PY code/muse_keptracks/06_make_entry.py
echo RUN_ALL_DONE
