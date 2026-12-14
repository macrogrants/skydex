#!/bin/sh
# Load-gated single-worker launcher for muse_darkcensus: wait while load1 >= 40, never start at >= 48.
# Usage: sh run_gated.sh <script.py> [args...]
set -e
L=9.35
echo "load1= gate: wait>=40 never>=48"
awk -v l="" "BEGIN{exit !(l<40)}" || { echo "GATE: load1 at least 40, not starting (retry later)" >&2; exit 9; }
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python ""
