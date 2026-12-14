#!/bin/sh
# Rebuilds the program 1043 tile-step persistence latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_1043persistencemap/run_gated.sh"
$G .venv/bin/python code/muse_1043persistencemap/01_select.py
$G .venv/bin/python code/muse_1043persistencemap/02_stack.py
$G .venv/bin/python code/muse_1043persistencemap/03_templates.py
$G .venv/bin/python code/muse_1043persistencemap/03b_median.py
$G .venv/bin/python code/muse_1043persistencemap/04_planted.py
$G .venv/bin/python code/muse_1043persistencemap/05_fig.py
$G .venv/bin/python code/muse_1043persistencemap/06_entry.py
