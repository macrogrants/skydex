#!/bin/sh
# Image-level injections for one strip: run_imginj.sh <code dir: lmcshort|m13> <det> <date> <row0> [n events]
# Needs: the strip (strip.py), and the stars table of the set from the main search.
set -e
cd "$(dirname "$0")/../.."
D=$1; DET=$2; DATE=$3; ROW0=$4; N=${5:-3000}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python -W ignore"
SEARCH=work/$D/search; OUT=work/$D/imginj; mkdir -p $OUT/search
DRIVER=03_search.py; [ "$D" = m13 ] && DRIVER=03b_search_imginj.py
$PY code/$D/imginj.py psf --det $DET --date $DATE --row0 $ROW0
$PY code/$D/imginj.py prepare --det $DET --date $DATE --row0 $ROW0 --n $N --search $SEARCH
$PY code/$D/$DRIVER --det $DET --date $DATE --injfile $OUT/inj_${DET}_d${DATE}.npz --nomodes --ninj 0 --nflare 0 --outdir $OUT/search
