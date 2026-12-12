#!/bin/bash
# muse_xray chain, in order. 01 (exposure-square footprint) and 03 (row-level
# matcher) are superseded by 01b and 03b per dated amendments A1/A3 in RULES.md
# and are kept in the folder for transparency; they are not re-run here.
set -e
cd the project root
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/01b_footprint_xray.py >> work/muse_xray/01b_stdout.txt 2>&1
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/02_extract_roman.py >> work/muse_xray/02_stdout.txt 2>&1
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/03b_match_dedup.py >> work/muse_xray/03b_stdout.txt 2>&1
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/04_classify.py >> work/muse_xray/04_stdout.txt 2>&1
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/05_summary.py >> work/muse_xray/05_stdout.txt 2>&1
bash code/muse_xray/run_gate.sh work/muse_xray/gate_log.txt .venv/bin/python code/muse_xray/06_make_entry.py >> work/muse_xray/06_stdout.txt 2>&1
