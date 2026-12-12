#!/bin/bash
# stamps for the remaining fields, two workers at a time (the third process slot is kept for the analysis), started after the given PIDs have exited
# usage: run_stamps_chain.sh "<pids to wait for>" field1 field2 ...
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root
for p in $1; do while kill -0 $p 2>/dev/null; do sleep 20; done; done
shift
for f in "$@"; do
  pids=""
  for i in 0 1; do nice -n 19 ionice -c3 .venv/bin/python code/tde/02_stamps.py $f $i 2 --nchunk 12 > work/tde/logs/stamps_${f}_$i.log 2>&1 & pids="$pids $!"; done
  wait $pids
  echo "$(date -u +%FT%TZ) $f stamps done" >> work/tde/logs/chain.log
done
