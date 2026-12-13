#!/bin/bash
# muse_galasym - pipeline as executed (see work/muse_galasym/RULES.md).
# 1 worker, nice -n 19 ionice -c3, single-threaded env; check 1-minute load <27 before each
# compute step (start nothing at >=32). No git/PR/publishing by the agent.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L (gate: <27 to start)"
if [ "$(echo "$L < 27" | bc)" -ne 1 ]; then echo "load gate: not starting"; exit 1; fi
$PY code/muse_galasym/01_sample.py
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"
if [ "$(echo "$L < 27" | bc)" -ne 1 ]; then echo "load gate: not starting stamps"; exit 1; fi
nice -n 19 ionice -c3 $PY code/muse_galasym/02_stamps_measure.py
L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"
if [ "$(echo "$L < 27" | bc)" -ne 1 ]; then echo "load gate: not starting controls"; exit 1; fi
nice -n 19 ionice -c3 $PY code/muse_galasym/03_controls.py
$PY code/muse_galasym/04_synthetics.py
$PY code/muse_galasym/05_summary_figs.py
$PY code/muse_galasym/05b_checks.py
$PY code/muse_galasym/06_make_entry.py
# stage into a scratch checkout + offline validator (coordinator runs any live validator)
# bash skydex/muse_galasym/stage_muse_galasym.sh <scratch-checkout>  # run with a real scratch checkout path
