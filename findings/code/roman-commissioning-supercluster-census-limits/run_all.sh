#!/bin/bash
# muse_superclusters pipeline (RULES.md frozen 2026-12-12 before any density map).
# Canonical order; use run_all_gated.sh to execute under the load gate.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
for prog in 1049 1062 1084; do $PY code/muse_superclusters/01_census.py $prog; done
for prog in 1049 1062 1084; do $PY code/muse_superclusters/02_controls.py $prog; done
$PY code/muse_superclusters/04_planted.py
$PY code/muse_superclusters/05_inventory.py
$PY code/muse_superclusters/03_figs.py
$PY code/muse_superclusters/06_summary.py
$PY code/muse_superclusters/07_draft.py
