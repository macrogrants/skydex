#!/bin/sh
# muse_lmcpn pipeline, in order. One gated worker at a time on kurn:
# check the 1-minute load is <27 before each launch (nothing at >=32),
# run under nice -n 19 ionice -c3 with single-threaded numeric env vars.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_lmcpn/00_stepzero.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/01_simbad.py
# RULES.md was frozen 2026-12-12 after 00/01 and before 02/03 counting (see work/muse_lmcpn/RULES.md)
nice -n 19 ionice -c3 $PY code/muse_lmcpn/02_parent.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/03_select.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/04_pixel.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/05_disposition.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/06_figures.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/07_make_entry.py
nice -n 19 ionice -c3 $PY code/muse_lmcpn/08_bundle.py
# staging (dry run into a scratch checkout; planted-file proof in HANDOFF.md):
# sh skydex/muse_lmcpn/stage_muse_lmcpn.sh <scratch-checkout>
