#!/bin/sh
# Rebuilds the Kepler-tile 1087 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_keppersistencemap/run_gated.sh"
$G .venv/bin/python code/muse_keppersistencemap/01_select.py
$G .venv/bin/python code/muse_keppersistencemap/02_stack.py
$G .venv/bin/python code/muse_keppersistencemap/03_templates.py
$G .venv/bin/python code/muse_keppersistencemap/03b_median.py
$G .venv/bin/python code/muse_keppersistencemap/03c_medmaps.py
$G .venv/bin/python code/muse_keppersistencemap/04_planted.py
$G .venv/bin/python code/muse_keppersistencemap/05_fig.py
$G .venv/bin/python code/muse_keppersistencemap/06_entry.py
