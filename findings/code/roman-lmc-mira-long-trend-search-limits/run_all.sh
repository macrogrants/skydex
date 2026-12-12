#!/bin/bash
# lmcmira: cross-epoch long-trend search in LMC 1018. Sequential = 1 worker.
# Check 1-min load <27 before starting (nothing at >=32); all steps nice/ionice, threads=1.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
C=code/muse_lmcmira; W=work/muse_lmcmira
mkdir -p $W/fig
$PY $C/01_audit.py > $W/audit_run.log 2>&1
$PY $C/01b_controls_agg.py > $W/01b.log 2>&1
$PY $C/02c_epochs_bydate.py > $W/02c.log 2>&1
$PY $C/02d_join.py > $W/02d.log 2>&1
$PY $C/02b_sat_diag.py > $W/02b_sat_diag2.log 2>&1
$PY $C/03_select.py > $W/03_select3.log 2>&1
$PY $C/04_inject.py > $W/04_inject.log 2>&1
$PY $C/05_pixel.py > $W/05_pixel.log 2>&1
$PY $C/06_fig.py > $W/06_fig.log 2>&1
$PY $C/07_entry.py > $W/07_entry.log 2>&1
