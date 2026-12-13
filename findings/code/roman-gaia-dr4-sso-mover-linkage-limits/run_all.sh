#!/bin/sh
# muse_gaiadr4sso pipeline. Run from project root. 1 worker, threads=1 (set in each
# script before numpy and again here), nice/ionice at launch.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_gaiadr4sso/00_inventory.py
$PY code/muse_gaiadr4sso/00b_sso_source_schema.py
$PY code/muse_gaiadr4sso/01_universe.py
$PY code/muse_gaiadr4sso/02_cones.py
$PY code/muse_gaiadr4sso/03_linkage.py
$PY code/muse_gaiadr4sso/04_orbit.py work/muse_gaiadr4sso/stagec_candidates.csv work/muse_gaiadr4sso/stagec_results.csv
$PY code/muse_gaiadr4sso/04_orbit.py work/muse_gaiadr4sso/stagec_candidates_ctrl.csv work/muse_gaiadr4sso/stagec_results_ctrl.csv
$PY code/muse_gaiadr4sso/05_figures.py
$PY code/muse_gaiadr4sso/06_build_entry.py
