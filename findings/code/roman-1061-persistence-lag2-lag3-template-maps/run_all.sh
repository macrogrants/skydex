#!/bin/sh
# Rebuilds the program 1061 lag-2/lag-3 persistence latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag2maps1061/run_gated.sh"
$G .venv/bin/python code/muse_lag2maps1061/00_audit_pairs.py
$G .venv/bin/python code/muse_lag2maps1061/01_select.py
$G .venv/bin/python code/muse_lag2maps1061/02_stack.py
$G .venv/bin/python code/muse_lag2maps1061/03_templates.py
$G .venv/bin/python code/muse_lag2maps1061/03b_median.py
$G .venv/bin/python code/muse_lag2maps1061/03c_medmaps.py
$G .venv/bin/python code/muse_lag2maps1061/03d_decay.py
$G .venv/bin/python code/muse_lag2maps1061/04_planted.py
$G .venv/bin/python code/muse_lag2maps1061/05_fig.py
$G .venv/bin/python code/muse_lag2maps1061/06_entry.py
