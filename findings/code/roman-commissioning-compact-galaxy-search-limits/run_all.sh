#!/bin/bash
# muse_compactgal pipeline (see work/muse_compactgal/RULES.md; amendments A1-A4).
# Run from project root. CRITICAL: every step is ONE computing worker (continuation cap).
# Before EACH launch read the 1-min load (cut -d' ' -f1 /proc/loadavg); launch only
# while below 26, start nothing at 32 or above. All steps: nice -n 19 ionice -c3,
# OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in shell AND at top of each script.
# Short single steps (verdict merge, figures, entry build, staging dry-run,
# offline validator) are exempt from the gate.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
# Masters: 1062/1084 reused read-only from work/highz/master; 1049/1061 built by:
#   nice -n 19 ionice -c3 $PY code/muse_compactgal/01_build_master.py 1049 work/highz/cat/1049 work/muse_compactgal/master/1049_0.parquet 1049
#   nice -n 19 ionice -c3 $PY code/muse_compactgal/01_build_master.py 1061 work/muse_clusters/catraw/1061 work/muse_compactgal/master/1061_0.parquet none
nice -n 19 ionice -c3 $PY code/muse_compactgal/02_select_v2.py
nice -n 19 ionice -c3 $PY code/muse_compactgal/02b_env.py
nice -n 19 ionice -c3 $PY code/muse_compactgal/02c_clusterz_env3.py
# A3 passers table:
nice -n 19 ionice -c3 $PY code/muse_compactgal/05_summary.py
# Skydex index check (index already built at work/skydex_index; do not rebuild):
#   $PY code/skydex/match.py --csv work/muse_compactgal/results/candidates_A3pass.csv --ra-col ra --dec-col dec --radius 5 --out work/muse_compactgal/results/skydex_matches.csv
# TAP control probes (optional, recorded in work/muse_compactgal/tap_probe*.log):
#   $PY code/muse_compactgal/06_tap_probe.py ; $PY code/muse_compactgal/06b_tap_probe2.py
# Known-object checks (batched; controls first, then per-cluster boxes):
nice -n 19 ionice -c3 $PY code/muse_compactgal/06_known_batch.py
# Pixel verification (04_pixels.py as amended by A4: largest F158 coadd per cell),
# one program per launch, load-gated, 1 worker at a time:
#   nice -n 19 ionice -c3 $PY code/muse_compactgal/04_pixels.py 1084
#   nice -n 19 ionice -c3 $PY code/muse_compactgal/04_pixels.py 1049
#   nice -n 19 ionice -c3 $PY code/muse_compactgal/04_pixels.py 1061
# Verdicts, figures, draft entry, staging (see skydex/muse_compactgal/stage_muse_compactgal.sh):
nice -n 19 ionice -c3 $PY code/muse_compactgal/07_verdicts.py
nice -n 19 ionice -c3 $PY code/muse_compactgal/08_figures.py skydex/muse_compactgal/roman-commissioning-compact-galaxy-search-limits
nice -n 19 ionice -c3 $PY code/muse_compactgal/09_make_entry.py
echo "pipeline steps done; pixel stage is per-program (see comments)"
