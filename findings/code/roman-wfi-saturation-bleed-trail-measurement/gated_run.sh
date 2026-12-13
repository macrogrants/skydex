#!/bin/sh
# gated_run.sh <logfile> <cmd...> : check 1-min load < 27 before launching the single worker.
# Task gate (<27 start, nothing >=32) overrides the older figures in AGENTS_COMMON.md history.
set -e
L=$(cut -d' ' -f1 /proc/loadavg)
python3 -c "import sys; sys.exit(0 if float(sys.argv[1])<27 else 1)" "$L" || { echo "load gate closed: $L >= 27, not launching: $*" >&2; exit 75; }
echo "load gate open: $L ; launching: $*"
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@"
