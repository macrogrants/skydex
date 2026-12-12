#!/bin/bash
# muse_eclipse full chain (run from repo root). Workers are gated by run_queue.py
# (continuation cap: max 1 concurrent, load<27 checked before each launch).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. Real / inverted / scrambled BLS search (36 M13 sets + 108 bulge units)
nice -n 19 ionice -c3 $PY code/muse_eclipse/run_queue.py search
# 2. Collect stage counts, dedup passers, bycatch matches
nice -n 19 ionice -c3 $PY code/muse_eclipse/05_collect.py
# 3. Folded figures for every catalogue passer (viewed before vetting)
nice -n 19 ionice -c3 $PY code/muse_eclipse/07_figures.py
# 4. Pixel verification of passers (cap 60)
nice -n 19 ionice -c3 $PY code/muse_eclipse/06_pixelvet.py --cap 60
# 5. SIMBAD/VSX direct checks with controls
nice -n 19 ionice -c3 $PY code/muse_eclipse/08_simbad.py
# 6. Injections: M13 sampled detectors x2 dates, bulge sampled units
nice -n 19 ionice -c3 $PY code/muse_eclipse/run_queue.py inject_m13 wfi01_d0 wfi01_d1 wfi05_d0 wfi05_d1 wfi09_d0 wfi09_d1 wfi13_d0 wfi13_d1 wfi17_d0 wfi17_d1
nice -n 19 ionice -c3 $PY code/muse_eclipse/run_queue.py inject_bulge f0_n2_wfi05 f1_n2_wfi05 f2_n2_wfi05 f3_n2_wfi05 f4_n2_wfi05 f5_n2_wfi05 f0_n2_wfi13 f1_n2_wfi13 f2_n2_wfi13 f3_n2_wfi13 f4_n2_wfi13 f5_n2_wfi13
nice -n 19 ionice -c3 $PY code/muse_eclipse/09_inject_summary.py
# 7. Recomputed summary + screen plane, then build scoped limits entry (added 2026-12-12 continuation; cap 1 worker via run_queue.py)
nice -n 19 ionice -c3 $PY code/muse_eclipse/11_summary.py
nice -n 19 ionice -c3 $PY code/muse_eclipse/10_entry.py
