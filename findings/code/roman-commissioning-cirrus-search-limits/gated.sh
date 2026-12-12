#!/bin/zsh
# usage: gated.sh <logfile> <cmd...>  -- waits for load<27, runs 1 worker nice/ionice
LOG=$1; shift
while true; do
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
  if [ "$OK" = "1" ]; then break; fi
  echo "$(date -u +%H:%M:%S) gate load=$L waiting" >> "$LOG"; sleep 20
done
echo "$(date -u +%H:%M:%S) launch load=$L cmd=$*" >> "$LOG"
nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "$@"
