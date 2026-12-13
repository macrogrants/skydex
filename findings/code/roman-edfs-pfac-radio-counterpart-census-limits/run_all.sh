#!/bin/sh
# muse_radiocounter reproduce chain (1 worker, gated launches are the caller's responsibility).
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_radiocounter/00_canary.py
$PY code/muse_radiocounter/00b_canary2.py
$PY code/muse_radiocounter/01_fetch_radio.py
$PY code/muse_radiocounter/01b_racs_firstprobe.py
$PY code/muse_radiocounter/02_clean_radio.py
$PY code/muse_radiocounter/03_extract_roman.py
$PY code/muse_radiocounter/04_match.py
$PY code/muse_radiocounter/05_classify.py
$PY code/muse_radiocounter/06_pixels.py
$PY code/muse_radiocounter/07_make_entry.py
