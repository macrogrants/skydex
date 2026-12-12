#!/bin/bash
# candidate-level steps of one field: geometry and cutouts, positional accuracy from injections, rule N, light curves, alert brokers, catalogues
# usage: run_field_cands.sh <field>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs; D=work/tde/$f
$PY code/tde/07_cand.py $f $D/list_cand.csv cand --png > $LOG/geom_cand_$f.log 2>&1
[ -f $D/geom_inj.csv ] || $PY code/tde/07_cand.py $f $D/list_inj.csv inj --stamps stamps_inj > $LOG/geom_inj_$f.log 2>&1
$PY code/tde/11_nuclear.py $f > $LOG/nuclear_$f.log 2>&1
$PY code/tde/10_lightcurve.py $f $D/list_cand.csv $D/cand_lightcurves.csv > $LOG/lc_$f.log 2>&1
mkdir -p $D/ext
$PY code/tde/x02_brokers.py $D/cand_positions.csv $D/ext/brokers.csv 3 > $LOG/brokers_$f.log 2>&1
$PY code/tde/x01_external.py $D/cand_positions.csv $D/ext > $LOG/ext_$f.log 2>&1
$PY code/tde/12_classify.py $f > $LOG/classify_$f.log 2>&1
echo "$(date -u +%FT%TZ) $f candidate steps done" >> $LOG/chain.log
