#!/bin/sh
# Rebuilds the LMC lag-5 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag5mapslmc/run_gated.sh"
$G .venv/bin/python code/muse_lag5mapslmc/00_audit_pairs.py
$G .venv/bin/python code/muse_lag5mapslmc/01_select.py
$G .venv/bin/python code/muse_lag5mapslmc/02_stack.py
$G .venv/bin/python code/muse_lag5mapslmc/03_templates.py
$G .venv/bin/python code/muse_lag5mapslmc/03b_median.py
$G .venv/bin/python code/muse_lag5mapslmc/03c_medmaps.py
$G .venv/bin/python code/muse_lag5mapslmc/03d_decay.py
$G .venv/bin/python code/muse_lag5mapslmc/04_planted.py
$G .venv/bin/python code/muse_lag5mapslmc/05_fig.py
$G .venv/bin/python code/muse_lag5mapslmc/06_entry.py
