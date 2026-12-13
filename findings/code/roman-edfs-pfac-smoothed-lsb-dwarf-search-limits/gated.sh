#!/bin/sh
# Start the given command only while 1-min load <27; never at >=32. Waits in background.
while true; do
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l<27)?1:0}')
  if [ "$OK" = "1" ]; then break; fi
  sleep 15
done
echo "gate open load=$L starting: $*" >> work/muse_smoothdwarfs/results/gate.log
exec nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python -u "$@"
