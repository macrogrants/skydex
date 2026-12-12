#!/bin/bash
# everything after the photometry, for one field (used when the zero points, noise model or rules file change; the photometry of the real data is not
# repeated; the injections are remade because they are scaled by the zero points)
# usage: run_field_redo.sh <field>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs; RULES=work/tde/RULES_tde_2026-12-12.json
$PY code/tde/04_diff.py $f > $LOG/diff_$f.log 2>&1
$PY code/tde/06_inject.py $f --n 6000 > $LOG/inject_$f.log 2>&1
$PY code/tde/03_measure.py $f --tag inj > $LOG/measure_inj_$f.log 2>&1
$PY code/tde/04_diff.py $f --tag inj --model base > $LOG/diff_inj_$f.log 2>&1
$PY code/tde/05_select.py $f $RULES > $LOG/select_$f.log 2>&1
$PY code/tde/05_select.py $f $RULES --tag inj > $LOG/select_inj_$f.log 2>&1
$PY code/tde/06b_efficiency.py $f $RULES > $LOG/eff_$f.log 2>&1
$PY code/tde/08_known.py $f > $LOG/known_$f.log 2>&1
$PY code/tde/05b_after_select.py $f > $LOG/after_$f.log 2>&1
echo "$(date -u +%FT%TZ) $f redo done" >> $LOG/chain.log
