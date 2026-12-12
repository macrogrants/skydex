#!/bin/zsh
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for s in 00_theory.py 01_positive.py 02_select.py 02b_sample.py 03_pixel.py 04_known.py 05_figures.py 07_epochs.py 08_latent.py 06_make_entry.py; do
  L=$(cut -d" " -f1 /proc/loadavg)
  echo "load $L before $s"
  nice -n 19 ionice -c3 .venv/bin/python code/muse_qsolocus/$s
done
