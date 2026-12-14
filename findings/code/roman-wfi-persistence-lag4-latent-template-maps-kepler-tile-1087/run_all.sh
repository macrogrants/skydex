#!/bin/sh
# Rebuilds the Kepler-tile 1087 lag-4 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag4mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag4mapskep/00_audit.py
$G .venv/bin/python code/muse_lag4mapskep/01_select.py
$G .venv/bin/python code/muse_lag4mapskep/02_stack.py
$G .venv/bin/python code/muse_lag4mapskep/03_templates.py 4
$G .venv/bin/python code/muse_lag4mapskep/03b_median.py 4
$G .venv/bin/python code/muse_lag4mapskep/03c_medmaps.py 4
$G .venv/bin/python code/muse_lag4mapskep/04_planted.py 4
$G .venv/bin/python code/muse_lag4mapskep/05_fig.py
$G .venv/bin/python code/muse_lag4mapskep/06_entry.py
