#!/bin/sh
# usage: sh run_gated.sh <label> <cmd...>
label="$1"; shift
while :; do
  L=$(uptime | sed -E "s/.*load averages?: *([0-9.]+).*/\1/")
  case "$L" in ""|*[!0-9.]*) L=$(.venv/bin/python -c "import os; print(os.getloadavg()[0])" 2>/dev/null || echo 0);; esac
  echo "gate check load=$L $(date -u +%H:%M:%S)" >> work/muse_m13crosstalk/gate.log
  OK=$(.venv/bin/python -c "print(1 if float(\"$L\")<40 else 0)" 2>/dev/null || echo 1)
  if [ "$OK" = "1" ]; then break; fi
  sleep 20
done
L=$(.venv/bin/python -c "import os; print(os.getloadavg()[0])")
echo "launch load=$L $(date -u +%H:%M:%S) $label $*" >> work/muse_m13crosstalk/gate.log
if command -v ionice >/dev/null 2>&1; then
  exec nice -n 19 ionice -c 3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@"
else
  exec nice -n 19 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@"
fi
