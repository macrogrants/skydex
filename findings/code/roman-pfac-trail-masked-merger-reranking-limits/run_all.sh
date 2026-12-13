#!/bin/bash
# muse_mergers2 - pipeline as executed (see work/muse_mergers2/RULES.md incl. amendment A1).
# Every compute step was run gated: 1-min load <35 checked before each launch, max 1 worker,
# nice -n 19 ionice -c3, single-threaded env vars set before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. bright catalogue (AB<19 point-like) + frozen v1 mask/ranking (superseded by A1; diagnostics kept)
$PY code/muse_mergers2/01_mask_rank.py
# 2. Amendment A1 corridor mask + masked top-20 (primary)
$PY code/muse_mergers2/01b_mask_rank_a1.py
# 3. F158/F106 stamps for the A1 masked top-20, pixel stats, blind sheets
$PY code/muse_mergers2/02_stamps.py
# 4. zooms for centred-knot cases (all artefact_blend on inspection)
$PY code/muse_mergers2/04_zoom.py MM2-1084-02 MM2-1084-06 MM2-1084-07 MM2-1084-10 MM2-1084-11 MM2-1084-16 MM2-1084-19 MM2-1084-20
# 5. visual classifications + summary counts (classes recorded by hand from blind sheets/zooms)
$PY code/muse_mergers2/05_summary.py
# 6. Skydex index cones (10 arcsec) on all 20 masked positions (no new clear case: SIMBAD not run, see entry)
$PY code/skydex/match.py --csv work/muse_mergers2/skydex_input_top20.csv --ra-col ra --dec-col dec --id-col code --radius 10 --out work/muse_mergers2/skydex_matches_top20.csv
# 7. scoped-limits draft entry + montage + tables bundle
$PY code/muse_mergers2/06_make_entry.py
# 8. stage into a scratch checkout + offline validator (coordinator runs the live validator)
bash skydex/muse_mergers2/stage_muse_mergers2.sh <scratch-checkout>
