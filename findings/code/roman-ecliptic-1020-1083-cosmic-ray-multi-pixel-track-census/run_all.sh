#!/bin/sh
# muse_ecliptictracks chain (kurn only, 1 worker, gates wait>=40 never>=48).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
G="$PY code/muse_ecliptictracks/gated_run.py"
$G $PY code/muse_ecliptictracks/01_inventory.py
$G $PY code/muse_ecliptictracks/02_pilot_planted.py
$G $PY code/muse_ecliptictracks/03_census.py
$PY code/muse_ecliptictracks/04_analyze.py
$G $PY code/muse_ecliptictracks/05_catrows.py
$PY code/muse_ecliptictracks/06_figures.py
$PY code/muse_ecliptictracks/07_make_entry.py
echo RUN_ALL_DONE
