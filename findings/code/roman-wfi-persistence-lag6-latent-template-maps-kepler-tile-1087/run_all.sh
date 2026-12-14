#!/bin/sh
# Rebuilds the Kepler-tile 1087 lag-6 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag6mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag6mapskep/00_audit.py
$G .venv/bin/python code/muse_lag6mapskep/01_select.py
$G .venv/bin/python code/muse_lag6mapskep/02_stack.py
$G .venv/bin/python code/muse_lag6mapskep/03_templates.py 6
$G .venv/bin/python code/muse_lag6mapskep/03b_median.py 6
$G .venv/bin/python code/muse_lag6mapskep/03c_medmaps.py 6
$G .venv/bin/python code/muse_lag6mapskep/04_planted.py 6
$G .venv/bin/python code/muse_lag6mapskep/05_fig.py
$G .venv/bin/python code/muse_lag6mapskep/06_entry.py
