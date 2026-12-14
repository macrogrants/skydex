#!/bin/sh
# Rebuilds the ecliptic 1020/1083 lag-2/lag-3 latent template-map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag2mapsecliptic/run_gated.sh"
$G .venv/bin/python code/muse_lag2mapsecliptic/00_audit_pairs.py
$G .venv/bin/python code/muse_lag2mapsecliptic/01_select.py
$G .venv/bin/python code/muse_lag2mapsecliptic/02_stack.py
$G .venv/bin/python code/muse_lag2mapsecliptic/03_templates.py
$G .venv/bin/python code/muse_lag2mapsecliptic/04_planted.py
$G .venv/bin/python code/muse_lag2mapsecliptic/05_fig.py
$G .venv/bin/python code/muse_lag2mapsecliptic/06_entry.py
