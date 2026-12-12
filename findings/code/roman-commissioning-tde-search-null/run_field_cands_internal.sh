#!/bin/bash
# candidate-level steps of one field that need no catalogue service except the alert brokers (used for pfac1084, where 99 one-filter objects
# made the full catalogue pass of run_field_cands.sh too slow; x01_external.py is then run on the galaxies that survive the internal checks)
# usage: run_field_cands_internal.sh <field>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs; D=work/tde/$f
$PY code/tde/04b_psfcheck.py $f > $LOG/psfcheck_$f.log 2>&1
$PY code/tde/07_cand.py $f $D/list_cand.csv cand --png > $LOG/geom_cand_$f.log 2>&1
[ -f $D/geom_inj.csv ] || $PY code/tde/07_cand.py $f $D/list_inj.csv inj --stamps stamps_inj > $LOG/geom_inj_$f.log 2>&1
$PY code/tde/11_nuclear.py $f > $LOG/nuclear_$f.log 2>&1
$PY code/tde/10_lightcurve.py $f $D/list_cand.csv $D/cand_lightcurves.csv > $LOG/lc_$f.log 2>&1
$PY code/tde/17_local.py $f > $LOG/local_$f.log 2>&1
$PY code/tde/15_summaries.py $f > $LOG/summaries_$f.log 2>&1
mkdir -p $D/ext
$PY code/tde/x02_brokers.py $D/cand_positions.csv $D/ext/brokers.csv 3 > $LOG/brokers_$f.log 2>&1
echo "$(date -u +%FT%TZ) $f internal candidate steps done" >> $LOG/chain.log
