#!/bin/sh
# Rebuilds the program 1007 lag-4 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag4maps1007/run_gated.sh"
$G .venv/bin/python code/muse_lag4maps1007/00_audit_pairs.py
$G .venv/bin/python code/muse_lag4maps1007/01_select.py
sh code/muse_lag4maps1007/run_stack.sh
$G .venv/bin/python code/muse_lag4maps1007/03_templates.py
$G .venv/bin/python code/muse_lag4maps1007/03d_decay.py
$G .venv/bin/python code/muse_lag4maps1007/04_planted.py
$G .venv/bin/python code/muse_lag4maps1007/05_fig.py
$G .venv/bin/python code/muse_lag4maps1007/06_entry.py
