#!/bin/sh
# Rebuilds the Kepler-tile 1087 lag-8 latent template map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag8mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag8mapskep/00_audit.py
$G .venv/bin/python code/muse_lag8mapskep/01_select.py
$G .venv/bin/python code/muse_lag8mapskep/02_stack.py
$G .venv/bin/python code/muse_lag8mapskep/03_templates.py 8
$G .venv/bin/python code/muse_lag8mapskep/03b_median.py 8
$G .venv/bin/python code/muse_lag8mapskep/03c_medmaps.py 8
$G .venv/bin/python code/muse_lag8mapskep/04_planted.py 8
$G .venv/bin/python code/muse_lag8mapskep/05_fig.py
$G .venv/bin/python code/muse_lag8mapskep/06_entry.py
