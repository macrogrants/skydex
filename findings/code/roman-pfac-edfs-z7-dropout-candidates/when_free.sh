#!/bin/sh
# Start one single-threaded worker only once the 1-minute load is below 28 (machine ceiling of 2026-12-12 03:45 UTC: 60% of the cores);
# niced and idle I/O class.  Chains call this before every step, so each new process is started only after reading the load.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
until awk '{exit !($1<28)}' /proc/loadavg; do sleep 20; done
exec nice -n 19 ionice -c3 "$@"
