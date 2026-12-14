#!/bin/sh
# Rebuilds the program 1061 persistence latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_1061persistencemap/run_gated.sh"
$G .venv/bin/python code/muse_1061persistencemap/01_select.py
$G .venv/bin/python code/muse_1061persistencemap/02_stack.py
$G .venv/bin/python code/muse_1061persistencemap/03_templates.py
$G .venv/bin/python code/muse_1061persistencemap/03b_median.py
$G .venv/bin/python code/muse_1061persistencemap/03c_medmaps.py
$G .venv/bin/python code/muse_1061persistencemap/04_planted.py
$G .venv/bin/python code/muse_1061persistencemap/05_fig.py
$G .venv/bin/python code/muse_1061persistencemap/06_entry.py
