#!/bin/sh
# Rebuilds the M13 1055 lag-1 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_m13persistencemap/run_gated.sh"
$G .venv/bin/python code/muse_m13persistencemap/01_select.py
$G .venv/bin/python code/muse_m13persistencemap/02_stack.py
$G .venv/bin/python code/muse_m13persistencemap/03_templates.py
$G .venv/bin/python code/muse_m13persistencemap/03b_median.py
$G .venv/bin/python code/muse_m13persistencemap/03c_medmaps.py
$G .venv/bin/python code/muse_m13persistencemap/04_planted.py
$G .venv/bin/python code/muse_m13persistencemap/05_fig.py
$G .venv/bin/python code/muse_m13persistencemap/06_entry.py
