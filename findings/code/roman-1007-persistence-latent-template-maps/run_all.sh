#!/bin/sh
# Rebuilds the program 1007 lag-1 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_1007persistencemap/run_gated.sh"
$G .venv/bin/python code/muse_1007persistencemap/01_select.py
$G .venv/bin/python code/muse_1007persistencemap/02_stack.py
$G .venv/bin/python code/muse_1007persistencemap/03_templates.py
$G .venv/bin/python code/muse_1007persistencemap/04_planted.py
$G .venv/bin/python code/muse_1007persistencemap/05_fig.py
$G .venv/bin/python code/muse_1007persistencemap/06_entry.py
