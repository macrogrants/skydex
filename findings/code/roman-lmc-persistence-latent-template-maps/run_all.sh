#!/bin/sh
# Rebuilds the LMC latent template maps measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lmcpersistencemap/run_gated.sh"
$G .venv/bin/python code/muse_lmcpersistencemap/00_audit.py
$G .venv/bin/python code/muse_lmcpersistencemap/01_select.py
$G .venv/bin/python code/muse_lmcpersistencemap/02_stack.py
$G .venv/bin/python code/muse_lmcpersistencemap/03_templates.py
$G .venv/bin/python code/muse_lmcpersistencemap/03b_median.py
$G .venv/bin/python code/muse_lmcpersistencemap/03c_medmaps.py
$G .venv/bin/python code/muse_lmcpersistencemap/04_planted.py
$G .venv/bin/python code/muse_lmcpersistencemap/05_fig.py
$G .venv/bin/python code/muse_lmcpersistencemap/06_entry.py
