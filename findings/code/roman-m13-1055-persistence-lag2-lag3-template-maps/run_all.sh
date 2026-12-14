#!/bin/sh
# Rebuilds the M13 1055 lag-2/lag-3 latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag2mapsm13/run_gated.sh"
$G .venv/bin/python code/muse_lag2mapsm13/00_audit_pairs.py
$G .venv/bin/python code/muse_lag2mapsm13/01_select.py
$G .venv/bin/python code/muse_lag2mapsm13/02_stack.py
$G .venv/bin/python code/muse_lag2mapsm13/03_templates.py
$G .venv/bin/python code/muse_lag2mapsm13/03b_median.py
$G .venv/bin/python code/muse_lag2mapsm13/03c_medmaps.py
$G .venv/bin/python code/muse_lag2mapsm13/03d_decay.py
$G .venv/bin/python code/muse_lag2mapsm13/04_planted.py
$G .venv/bin/python code/muse_lag2mapsm13/05_fig.py
$G .venv/bin/python code/muse_lag2mapsm13/06_entry.py
