#!/bin/zsh
# usage: gated.sh <logfile> <cmd...>
# run from the project root on kurn. 1 worker; wait while load>=40, never start >=48.
LOG=$1; shift
while true; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l<40)?1:0}')
  if [ "$OK" = "1" ]; then break; fi
  echo "$(date -u +%FT%TZ) gate wait load=$L" >> "$LOG"
  sleep 20
done
L=$(cut -d' ' -f1 /proc/loadavg)
echo "$(date -u +%FT%TZ) start load=$L cmd=$*" >> "$LOG"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  nice -n 19 ionice -c3 "$@" >> "$LOG" 2>&1
RC=$?
echo "$(date -u +%FT%TZ) rc=$RC cmd=$*" >> "$LOG"
exit $RC
