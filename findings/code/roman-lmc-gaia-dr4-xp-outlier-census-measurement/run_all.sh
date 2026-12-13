#!/bin/sh
# muse_gaiadr4lmcxp pipeline in order (1 worker; caller sets nice/ionice + thread env + load gate).
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || true
PY=.venv/bin/python
$PY code/muse_gaiadr4lmcxp/00_stepzero.py
$PY code/muse_gaiadr4lmcxp/01_tap_inventory.py
$PY code/muse_gaiadr4lmcxp/02_tap_cone.py
$PY code/muse_gaiadr4lmcxp/02b_repair.py
$PY code/muse_gaiadr4lmcxp/03_outliers.py
$PY code/muse_gaiadr4lmcxp/04_simbad_verdicts.py
$PY code/muse_gaiadr4lmcxp/05_fig_tables.py
$PY code/muse_gaiadr4lmcxp/06_make_entry.py
