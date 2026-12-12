#!/bin/sh
# DECam (about 2016), Euclid VIS (2024.68) and Roman (2026.76) cutouts on one grid for the two white-dwarf candidates and the
# three candidates that need a subdwarf or cool white dwarf. Run from the project root.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P="nice -n 19 ionice -c3 .venv/bin/python -W ignore code/pm/30_decam_cutouts.py"; O=work/pm/edfs1062/cutouts3
$P B2 58.411904 -49.481715 58.411703 -49.481674 $O griz f106 8 > $O/B2.log 2>&1
$P B10 58.513991 -49.058825 58.513930 -49.058735 $O griz f106 8 > $O/B10.log 2>&1
$P B17 58.538448 -49.617499 58.538267 -49.617472 $O griz f106 8 > $O/B17.log 2>&1
$P B48 58.872464 -49.370254 58.872636 -49.370065 $O griz f106 8 > $O/B48.log 2>&1
$P B57 59.021209 -49.453478 59.021109 -49.453639 $O griz f106 8 > $O/B57.log 2>&1
