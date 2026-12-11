#!/bin/bash
# Phase 2 driver: for every detector run the real linker + 3 time-scrambled nulls, 3 jobs at a time, memory-capped.
cd /workspace/roman-s3
PY=/var/tmp/roman-s3-big/venv/bin/python
LOG=/var/tmp/roman-s3-big/logs; mkdir -p $LOG
job() { d=$1; s=$2; ulimit -v 8000000; if [ $s = 0 ]; then a=''; t=$d; else a="--scramble $s"; t=${d}_scr$s; fi
  [ -s products/run_$t.json ] && [ products/run_$t.json -nt scripts/link_tracklets.py ] && exit 0
  timeout 3000 $PY -u scripts/link_tracklets.py --det $d $a > $LOG/link_$t.log 2>&1; echo "$t exit $?" >> $LOG/driver.log; }
export -f job; export PY LOG
for d in $(seq -w 1 18); do for s in 0 1 2 3; do echo wfi$d $s; done; done | xargs -P 3 -n 2 bash -c 'job "$0" "$1"'
echo ALLDONE >> $LOG/driver.log
