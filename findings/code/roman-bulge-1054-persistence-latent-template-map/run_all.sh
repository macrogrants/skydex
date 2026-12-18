#!/bin/sh
# Rebuilds the bulge 1054 latent template-map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_bulgepersistencemap/run_gated.sh"
$G .venv/bin/python code/muse_bulgepersistencemap/01_select.py
$G .venv/bin/python code/muse_bulgepersistencemap/02_stack.py
$G .venv/bin/python code/muse_bulgepersistencemap/03_templates.py
$G .venv/bin/python code/muse_bulgepersistencemap/04_planted.py
$G .venv/bin/python code/muse_bulgepersistencemap/05_fig.py
$G .venv/bin/python code/muse_bulgepersistencemap/06_entry.py
