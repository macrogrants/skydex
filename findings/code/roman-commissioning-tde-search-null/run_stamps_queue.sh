#!/bin/bash
# Stamp-extraction queue.  usage: run_stamps_queue.sh <max concurrent stamp workers> "<field part nparts>" ...
# A worker is started only while the 1-minute load average is below 50 and fewer than <max> stamp workers of this user are running.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root
MAX=$1; shift
for job in "$@"; do
  set -- $job; f=$1; i=$2; n=$3
  while true; do
    run=$(pgrep -u $(id -u) -f "code/tde/02_stamps.py" | wc -l); load=$(cut -d' ' -f1 /proc/loadavg)
    if [ "$run" -lt "$MAX" ] && awk "BEGIN{exit !($load < 50)}"; then break; fi
    sleep 30
  done
  nohup nice -n 19 ionice -c3 .venv/bin/python code/tde/02_stamps.py $f $i $n > work/tde/logs/stamps_${f}_${i}of${n}.log 2>&1 &
  echo "$(date -u +%FT%TZ) started $f $i/$n pid $! (load $load, running $run)" >> work/tde/logs/queue.log
  sleep 20
done
