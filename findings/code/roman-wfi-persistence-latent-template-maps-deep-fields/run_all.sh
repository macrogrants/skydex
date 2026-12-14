#!/bin/sh
# Rebuilds the latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_persistencemapsdeep/run_gated.sh"
$G .venv/bin/python code/muse_persistencemapsdeep/01_select.py
$G .venv/bin/python code/muse_persistencemapsdeep/02_stack.py
$G .venv/bin/python code/muse_persistencemapsdeep/03_templates.py
$G .venv/bin/python code/muse_persistencemapsdeep/03b_median.py
$G .venv/bin/python code/muse_persistencemapsdeep/03c_medmaps.py
$G .venv/bin/python code/muse_persistencemapsdeep/04_planted.py
$G .venv/bin/python code/muse_persistencemapsdeep/05_fig.py
$G .venv/bin/python code/muse_persistencemapsdeep/06_entry.py
