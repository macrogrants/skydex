#!/bin/bash
# Gated launcher for muse_voiddwarfs pixel stage: 1 worker, load<35, nice/ionice.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
while true; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l<35)?1:0}')
  if [ "$OK" = "1" ]; then break; fi
  sleep 20
done
echo "gate open: load $L at $(date -u +%H:%M:%S)" >> work/muse_voiddwarfs/gate.log
nice -n 19 ionice -c3 .venv/bin/python code/muse_voiddwarfs/02_pixel.py >> work/muse_voiddwarfs/02.log 2>&1
echo "02_pixel exit:$? $(date -u +%H:%M:%S)" >> work/muse_voiddwarfs/gate.log
