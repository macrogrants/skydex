#!/bin/sh
# Run one analysis command at low priority once the machine load gate is open (1-minute load below 27).
# usage: sh code/irvar/gated.sh <logfile> <python script> [args...]
cd "$(dirname "$0")/../.." || exit 1
LOG="$1"; shift
.venv/bin/python -c "import sys; sys.path.insert(0,'code/irvar'); from common import wait_gate; print('gate open at load', wait_gate())" > "$LOG" 2>&1 || exit 1
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 nice -n 19 ionice -c3 .venv/bin/python "$@" >> "$LOG" 2>&1
