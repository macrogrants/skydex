#!/bin/zsh
# Gated chain (1 worker, load<27 reconfirmed before each step, nothing >=32):
# work/muse_knotclusters/gated_chain.sh ran 01_build_parent x3 then 02_stamps.
# Remaining steps (each load-gated, nice -n 19 ionice -c3, threads=1):
#   .venv/bin/python code/muse_knotclusters/04_inject_sheets.py
#   # blind visual classification of sheets/ + inj_sheets/ + zoom/ -> classifications_raw.csv, inj_classifications_raw.csv
#   .venv/bin/python code/muse_knotclusters/07_zoom.py
#   .venv/bin/python code/muse_knotclusters/05_summary.py
#   .venv/bin/python code/muse_knotclusters/03_checks.py work/muse_knotclusters/clear.csv 10
#   .venv/bin/python code/muse_knotclusters/06_make_entry.py roman-commissioning-knotty-galaxy-search-limits null-result
#   sh skydex/muse_knotclusters/stage_muse_knotclusters.sh <scratch-checkout> [plant]
