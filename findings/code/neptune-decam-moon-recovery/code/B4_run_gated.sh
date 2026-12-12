#!/bin/bash
# B4_stack.py for a list of CCDs, at most NPAR at a time (default 6), starting a worker only while the 1-minute load average is below 50.
# The count is of all B4_stack.py processes of this user, so the script can be started while earlier workers are still running.
# usage: bash code/satellite/B4_run_gated.sh <caldat> <ccd list file> [NPAR] [extra args for B4_stack.py]
night=$1; list=$2; npar=${3:-6}; extra=$4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p work/satellite/B4/$night/log
for ccd in $(cat "$list"); do
  if [ -e work/satellite/B4/$night/${ccd}_meta.json ] && [ -z "$extra" ]; then continue; fi
  while true; do
    n=$(ps -u "$USER" -o args= | grep -c "^.venv/bin/python -I code/satellite/B4_stack.py"); load=$(cut -d' ' -f1 /proc/loadavg)
    if [ "$n" -lt "$npar" ] && awk -v l="$load" 'BEGIN{exit !(l < 50)}'; then break; fi
    sleep 15          # pause inside the launcher (this bash has no 'wait -n'), then test the count and the load again
  done
  echo "$(date -u +%H:%M:%S) start $ccd (load $load, running $n)"
  nice -n 19 ionice -c3 .venv/bin/python -I code/satellite/B4_stack.py $night $ccd $extra > work/satellite/B4/$night/log/$ccd.log 2>&1 &
  sleep 2
done
wait; echo "$(date -u +%H:%M:%S) all done"
