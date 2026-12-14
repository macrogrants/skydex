#!/bin/sh
# Rebuilds the Kepler-tile 1087 lag-9 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag9mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag9mapskep/00_audit.py
$G .venv/bin/python code/muse_lag9mapskep/01_select.py
$G .venv/bin/python code/muse_lag9mapskep/02_stack.py
$G .venv/bin/python code/muse_lag9mapskep/03_templates.py 9
$G .venv/bin/python code/muse_lag9mapskep/03b_median.py 9
$G .venv/bin/python code/muse_lag9mapskep/03c_medmaps.py 9
$G .venv/bin/python code/muse_lag9mapskep/04_planted.py 9
$G .venv/bin/python code/muse_lag9mapskep/05_fig.py
$G .venv/bin/python code/muse_lag9mapskep/06_entry.py
