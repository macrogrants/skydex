#!/bin/sh
# Rebuilds the Kepler-tile 1087 lag-7 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag7mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag7mapskep/00_audit.py
$G .venv/bin/python code/muse_lag7mapskep/01_select.py
$G .venv/bin/python code/muse_lag7mapskep/02_stack.py
$G .venv/bin/python code/muse_lag7mapskep/03_templates.py 7
$G .venv/bin/python code/muse_lag7mapskep/03b_median.py 7
$G .venv/bin/python code/muse_lag7mapskep/03c_medmaps.py 7
$G .venv/bin/python code/muse_lag7mapskep/04_planted.py 7
$G .venv/bin/python code/muse_lag7mapskep/05_fig.py
$G .venv/bin/python code/muse_lag7mapskep/06_entry.py
