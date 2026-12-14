#!/bin/sh
# Rebuilds the program 1043 tile-step persistence lag-2/lag-3 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag2maps1043/run_gated.sh"
$G .venv/bin/python code/muse_lag2maps1043/00_audit_pairs.py
$G .venv/bin/python code/muse_lag2maps1043/01_select.py
$G .venv/bin/python code/muse_lag2maps1043/02_stack.py
$G .venv/bin/python code/muse_lag2maps1043/03_templates.py
$G .venv/bin/python code/muse_lag2maps1043/03b_median.py
$G .venv/bin/python code/muse_lag2maps1043/03d_decay.py
$G .venv/bin/python code/muse_lag2maps1043/04_planted.py
$G .venv/bin/python code/muse_lag2maps1043/05_fig.py
$G .venv/bin/python code/muse_lag2maps1043/06_entry.py
