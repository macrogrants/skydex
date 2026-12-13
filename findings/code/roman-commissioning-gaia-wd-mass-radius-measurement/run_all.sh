#!/bin/sh
# muse_wdmass pipeline, in order. Run from project root. Load gate <35 checked
# before each numeric step by the shell wrapper of the operator; steps here are
# single-threaded (thread vars set at script tops) and run under nice/ionice.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python code/muse_wdmass/01_build_sample.py
.venv/bin/python code/muse_wdmass/02_gaia_errors.py
.venv/bin/python code/muse_wdmass/03_measure.py
.venv/bin/python code/muse_wdmass/04_summary_figs.py
.venv/bin/python code/muse_wdmass/06_make_entry.py
# Skydex cones (all 14 objects, 2 arcsec) are run separately:
#   python code/skydex/match.py --csv work/muse_wdmass/results/skydex_query.csv --radius 2 --out work/muse_wdmass/results/skydex_matches.csv
