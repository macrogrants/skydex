#!/bin/sh
# Rebuilds the lag-4 to lag-9 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag4mapsdeep/run_gated.sh"
$G .venv/bin/python code/muse_lag4mapsdeep/00_audit_pairs.py
$G .venv/bin/python code/muse_lag4mapsdeep/01_select.py
$G .venv/bin/python code/muse_lag4mapsdeep/02_stack.py
$G .venv/bin/python code/muse_lag4mapsdeep/03_templates.py
$G .venv/bin/python code/muse_lag4mapsdeep/03b_median.py
$G .venv/bin/python code/muse_lag4mapsdeep/03c_medmaps.py
$G .venv/bin/python code/muse_lag4mapsdeep/03d_decay.py
$G .venv/bin/python code/muse_lag4mapsdeep/04_planted.py
$G .venv/bin/python code/muse_lag4mapsdeep/05_fig.py
$G .venv/bin/python code/muse_lag4mapsdeep/06_entry.py
