#!/bin/sh
# Field C: measurement chain after the fetches (38-41, 46). usage: sh code/pm/53_kepler_pipeline.sh [max_workers=8] [skipfirst|resume]
# resume: keeps the finished parts of the Roman step (roman_<i>.out ending in "done"), waits for parts still running, runs the rest.
# Run from the project root, in the background. PM_FIELD selects the work directory (default kepler1087).
# Load gate (rule of 2026-12-12 04:45 UTC): a process is started only when the 1-minute load is below 27, read again before
# every start; while it is not, the script waits (it looks every 20 s) and starts nothing. The Roman step is cut into 24 parts
# so that the number of workers follows the load: at most max_workers at a time, each started after its own look at the load,
# and at least 20 s apart so that the load figure has begun to include the previous one.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
N=${1:-8}; F=${PM_FIELD:-kepler1087}; O=work/pm/$F; PY=".venv/bin/python"; RUN="nice -n 19 ionice -c3 $PY"; NP=24
load() { cut -d' ' -f1 /proc/loadavg | cut -d. -f1; }
gate() { while [ $(load) -ge 27 ]; do sleep 20; done; }
if [ "$2" != "skipfirst" ] && [ "$2" != "resume" ]; then
  gate; W=$((27 - $(load))); [ $W -gt $N ] && W=$N; [ $W -lt 1 ] && W=1
  PM_WORKERS=$W $RUN code/pm/42_kepler_first.py > $O/first.out 2>&1 || { echo "42 failed"; exit 1; }
fi
if [ "$2" = "resume" ]; then for p in $(ps -u $(id -un) -o pid,args | grep "[4]3_kepler_roman.py" | awk '{print $1}'); do tail --pid=$p -f /dev/null; done
else rm -f $O/match/*.parquet $O/roman_[0-9]*.out; fi
i=0; pids=""
while [ $i -lt $NP ]; do
  if [ "$2" = "resume" ] && grep -q "^done" $O/roman_$i.out 2>/dev/null; then i=$((i+1)); continue; fi
  run=0; for p in $pids; do kill -0 $p 2>/dev/null && run=$((run+1)); done
  if [ $run -lt $N ] && [ $(load) -lt 27 ]; then $RUN code/pm/43_kepler_roman.py $i $NP > $O/roman_$i.out 2>&1 & pids="$pids $!"; i=$((i+1)); fi
  sleep 20
done; wait
[ $(grep -l "^done" $O/roman_[0-9]*.out | wc -l) -eq $NP ] || { echo "a Roman worker failed"; exit 1; }
for s in "44_kepler_combine.py" "45_kepler_select.py" "47_kepler_uhs.py" "48_kepler_fast.py" "50_kepler_final.py 40 1 1"; do
  gate; $RUN code/pm/$s > $O/$(echo $s | cut -d_ -f3 | cut -d. -f1).out 2>&1 || { echo "$s failed"; exit 1; }
done
echo pipeline finished
