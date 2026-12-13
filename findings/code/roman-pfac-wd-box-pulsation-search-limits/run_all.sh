#!/bin/bash
# muse_wdpuls pipeline (1 worker; check load<35 before each launch; nice/ionice in caller env)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 01_build_sample.py 02_withinvisit.py 03_controls_vet.py 04_pixel_latent.py 04b_pixel_corrected.py 05_summary.py 06_make_entry.py; do
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "load1=$L before $s"
  nice -n 19 ionice -c3 .venv/bin/python code/muse_wdpuls/$s
done
