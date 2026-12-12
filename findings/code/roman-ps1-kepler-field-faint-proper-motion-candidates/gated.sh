#!/bin/sh
# Run one command once the 1-minute load is below 27 (rule of 2026-12-12 04:45 UTC); looks every 20 s. usage: sh code/pm/gated.sh <command ...>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
while [ $(cut -d' ' -f1 /proc/loadavg | cut -d. -f1) -ge 27 ]; do sleep 20; done
exec nice -n 19 ionice -c3 "$@"
