#!/bin/sh
# muse_deepcosmictracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_deepcosmictracks/gated_run.py"
$G $PY code/muse_deepcosmictracks/01_inventory.py
$G $PY code/muse_deepcosmictracks/02_pilot_planted.py
$G $PY code/muse_deepcosmictracks/03_census.py
$G $PY code/muse_deepcosmictracks/04_analyze.py
$G $PY code/muse_deepcosmictracks/07_diag.py
$PY code/muse_deepcosmictracks/05_figures.py
$PY code/muse_deepcosmictracks/06_make_entry.py
echo RUN_ALL_DONE
