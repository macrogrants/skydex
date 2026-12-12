#!/bin/bash
# remake the injections of one field and everything that depends on them (used after the effective PSF was rebuilt, version 2 of 06_inject.py step 1)
# usage: run_field_reinject.sh <field> [pid to wait for]
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs; RULES=work/tde/RULES_tde_2026-12-12.json; D=work/tde/$f
[ -n "$2" ] && tail --pid=$2 -f /dev/null
$PY code/tde/06_inject.py $f --n 6000 > $LOG/inject_$f.log 2>&1
$PY code/tde/03_measure.py $f --tag inj > $LOG/measure_inj_$f.log 2>&1
$PY code/tde/04_diff.py $f --tag inj --model base > $LOG/diff_inj_$f.log 2>&1
$PY code/tde/05_select.py $f $RULES --tag inj > $LOG/select_inj_$f.log 2>&1
$PY code/tde/06b_efficiency.py $f $RULES > $LOG/eff_$f.log 2>&1
$PY code/tde/05b_after_select.py $f > $LOG/after_$f.log 2>&1
rm -f $D/geom_inj.csv
$PY code/tde/07_cand.py $f $D/list_inj.csv inj --stamps stamps_inj > $LOG/geom_inj_$f.log 2>&1
$PY code/tde/11_nuclear.py $f > $LOG/nuclear_$f.log 2>&1
$PY code/tde/12_classify.py $f > $LOG/classify_$f.log 2>&1
echo "$(date -u +%FT%TZ) $f reinject done" >> $LOG/chain.log
