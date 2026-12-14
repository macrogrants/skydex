#!/bin/sh
# muse_bulgetracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_bulgetracks/gated_run.py"
$G $PY code/muse_bulgetracks/01_inventory.py
$G $PY code/muse_bulgetracks/02_pilot_planted.py
$G $PY code/muse_bulgetracks/03_census.py
$PY code/muse_bulgetracks/04_analyze.py
$PY code/muse_bulgetracks/05_figures.py
$PY code/muse_bulgetracks/06_make_entry.py
echo RUN_ALL_DONE
