#!/bin/sh
# Gated launcher: 1 worker only, start only while 1-min load <27 (nothing at >=32).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate_open() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  # integer part < 27
  LI=$(printf "%s" "$L" | cut -d. -f1)
  [ "$LI" -lt 27 ]
}
while ! gate_open; do sleep 20; done
echo "gate open load=$(cut -d' ' -f1 /proc/loadavg) starting $(date -u +%FT%TZ)" >> work/muse_ymclusters/chain.log
sh code/muse_ymclusters/run_all.sh >> work/muse_ymclusters/chain.out 2>&1
echo "chain exit=$? $(date -u +%FT%TZ)" >> work/muse_ymclusters/chain.log
