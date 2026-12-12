#!/bin/bash
# analysis chain of one field after its stamps exist (one process at a time): star mask, injections, photometry, differences, controls
# then selection with the frozen rules, efficiency, known-object table
# usage: run_field_analysis.sh <field>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs
$PY code/tde/01b_gaia.py $f > $LOG/gaia_$f.log 2>&1
$PY code/tde/03_measure.py $f > $LOG/measure_$f.log 2>&1
code/tde/run_field_redo.sh $f
echo "$(date -u +%FT%TZ) $f analysis chain done" >> $LOG/chain.log
