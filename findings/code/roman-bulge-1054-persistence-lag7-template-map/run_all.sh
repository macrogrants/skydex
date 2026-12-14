#!/bin/sh
# Rebuilds the bulge 1054 lag-7 latent template-map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag7mapsbulge/run_gated.sh"
$G .venv/bin/python code/muse_lag7mapsbulge/00_audit_pairs.py
$G .venv/bin/python code/muse_lag7mapsbulge/01_select.py
$G .venv/bin/python code/muse_lag7mapsbulge/02_stack.py
$G .venv/bin/python code/muse_lag7mapsbulge/03_templates.py
$G .venv/bin/python code/muse_lag7mapsbulge/04_planted.py
$G .venv/bin/python code/muse_lag7mapsbulge/05_fig.py
$G .venv/bin/python code/muse_lag7mapsbulge/06_entry.py
