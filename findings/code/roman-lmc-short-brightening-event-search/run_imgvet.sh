#!/bin/sh
# After run_imginj.sh for one strip: frozen selection on its paired injections, then the pixel vetting of the image-level
# events that pass.  run_imgvet.sh <code dir: lmcshort|m13> <det> <date> <row0>
set -e
cd "$(dirname "$0")/../.."
D=$1; DET=$2; DATE=$3; ROW0=$4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python -W ignore"; OUT=work/$D/imginj
$PY code/$D/06_imgeff.py select --dir $OUT/search --only ${DET}_d${DATE}
$PY code/$D/imginj.py vet --det $DET --date $DATE --row0 $ROW0 --evaluated $OUT/search/${DET}_d${DATE}_imgi_eval.parquet --search $OUT/search
