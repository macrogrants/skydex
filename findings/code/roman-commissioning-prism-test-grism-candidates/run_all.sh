#!/bin/bash
# muse_prism pipeline (RULES.md P1-P6). Each numbered step is a gated worker (load<26 checked before launch
# by the operator/agent in HANDOFF.md); commands listed in execution order.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# P1 geometry (2 shards, max 2 workers); extension shards for dets 3,7,8,10,12 per 2026-12-12 RULES amendment:
nice -n 19 ionice -c3 $PY code/muse_prism/44_geom.py work/muse_prism/geom_shard0.csv >> work/muse_prism/geom0.log 2>&1 &
nice -n 19 ionice -c3 $PY code/muse_prism/44_geom.py work/muse_prism/geom_shard1.csv >> work/muse_prism/geom1.log 2>&1 &
wait
nice -n 19 ionice -c3 $PY code/muse_prism/44_geom.py work/muse_prism/geom_ext_shard0.csv >> work/muse_prism/geom_ext0.log 2>&1 &
nice -n 19 ionice -c3 $PY code/muse_prism/44_geom.py work/muse_prism/geom_ext_shard1.csv >> work/muse_prism/geom_ext1.log 2>&1 &
wait
nice -n 19 ionice -c3 $PY code/muse_prism/46b_hiermodel.py > work/muse_prism/hiermodel.log 2>&1
# objects + coverage:
nice -n 19 ionice -c3 $PY code/muse_prism/01_objects.py
nice -n 19 ionice -c3 $PY code/muse_prism/02_coverage.py work/muse_prism/objects_cand_ctrl.csv work/muse_prism/coverage_cand_ctrl.csv
nice -n 19 ionice -c3 $PY code/muse_prism/02_coverage.py work/muse_prism/objects_search_all.csv work/muse_prism/coverage_search_all.csv
# extraction (shard by exposure i/2, cand+ctrl; search sample separately):
nice -n 19 ionice -c3 $PY code/muse_prism/47b_extract.py work/muse_prism/objects_cand_ctrl.csv work/muse_prism/coverage_cand_ctrl.csv PRISM 0/2 >> work/muse_prism/extract0.log 2>&1 &
nice -n 19 ionice -c3 $PY code/muse_prism/47b_extract.py work/muse_prism/objects_cand_ctrl.csv work/muse_prism/coverage_cand_ctrl.csv PRISM 1/2 >> work/muse_prism/extract1.log 2>&1 &
wait
$PY code/muse_prism/49_stack_prism.py work/muse_prism/objects_cand_ctrl.csv PRISM cand,ctrl
$PY code/muse_prism/02_confirm.py
$PY code/muse_prism/04_pixel.py work/muse_prism/confirmation18.csv lam_peak_prism work/muse_prism/pixel18.csv
$PY code/muse_prism/05_injections.py
$PY code/muse_prism/07_latent_input.py work/muse_prism/confirmation18.csv lam_peak_prism work/muse_prism/latent_input.csv
nice -n 19 ionice -c3 $PY code/muse_prism/10_latent.py work/muse_prism/latent_input.csv $($PY -c "import pandas as pd; print(' '.join(pd.read_csv('work/muse_prism/confirmation18.csv').cid))")
# search sample (objects_search_ge3.csv built from coverage_search_all.csv >=3 frames):
nice -n 19 ionice -c3 $PY code/muse_prism/47b_extract.py work/muse_prism/objects_search_ge3.csv work/muse_prism/coverage_search_ge3.csv PRISM 0/2 >> work/muse_prism/extract_search0.log 2>&1 &
nice -n 19 ionice -c3 $PY code/muse_prism/47b_extract.py work/muse_prism/objects_search_ge3.csv work/muse_prism/coverage_search_ge3.csv PRISM 1/2 >> work/muse_prism/extract_search1.log 2>&1 &
wait
$PY code/muse_prism/49_stack_prism.py work/muse_prism/objects_search_ge3.csv PRISM cand 0/2
$PY code/muse_prism/49_stack_prism.py work/muse_prism/objects_search_ge3.csv PRISM cand 1/2
$PY code/muse_prism/03_search.py work/muse_prism/objects_search_ge3.csv work/muse_prism/search_all.csv
# catalogue checks (SIMBAD/DESI in 06_catalogue.py; Skydex via code/skydex/match.py existing index):
$PY code/muse_prism/06_catalogue.py work/muse_prism/catalogue_query.csv work/muse_prism/catalogue_checks.csv
$PY code/skydex/match.py --csv work/muse_prism/catalogue_query.csv --id-col cid --radius 10 --out work/muse_prism/skydex_matches.csv
