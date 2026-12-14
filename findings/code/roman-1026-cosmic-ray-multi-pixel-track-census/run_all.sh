#!/bin/sh
# muse_1026tracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_1026tracks/gated_run.py"
$G $PY code/muse_1026tracks/01_inventory.py
$G $PY code/muse_1026tracks/02_pilot_planted.py
$G $PY code/muse_1026tracks/03_census.py
$PY code/muse_1026tracks/04_analyze.py
$G $PY code/muse_1026tracks/05_catrows.py
$G $PY code/muse_1026tracks/05b_catclusters.py
$PY code/muse_1026tracks/06_figures.py
$PY code/muse_1026tracks/07_make_entry.py
echo RUN_ALL_DONE
