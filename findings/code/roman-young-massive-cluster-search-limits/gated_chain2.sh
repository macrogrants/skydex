#!/bin/sh
# Gated rerun: corrected injection (Amendment A2) + limits only. 1 worker, load<27 per launch.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate_open() {
  LI=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
  [ "$LI" -lt 27 ]
}
while ! gate_open; do sleep 20; done
echo "gate open load=$(cut -d' ' -f1 /proc/loadavg) starting $(date -u +%FT%TZ)" >> work/muse_ymclusters/chain2.log
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/03_inject.py >> work/muse_ymclusters/chain2.out 2>&1
echo "inject exit=$?" >> work/muse_ymclusters/chain2.log
while ! gate_open; do sleep 20; done
nice -n 19 ionice -c3 .venv/bin/python code/muse_ymclusters/06_limits_fig.py >> work/muse_ymclusters/chain2.out 2>&1
echo "limits exit=$? $(date -u +%FT%TZ) DONE" >> work/muse_ymclusters/chain2.log
