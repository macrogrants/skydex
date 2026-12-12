#!/bin/bash
# muse_lmcrgb: sequential catalogue-level CMD census. 1 worker. Gate load<27 before each launch segment.
set -e
cd "./../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
C=code/muse_lmcrgb; W=work/muse_lmcrgb
mkdir -p /fig
if [ "16" -ge 27 ]; then echo "load gate: not starting" >&2; exit 1; fi
 /00_stepzero.py > /00_stepzero.log 2>&1
 /01_census.py > /01_census.log 2>&1
 /01b_ogle_annulus.py > /01b.log 2>&1
 /02_fig.py > /02_fig.log 2>&1
 /03_entry.py > /03_entry.log 2>&1
