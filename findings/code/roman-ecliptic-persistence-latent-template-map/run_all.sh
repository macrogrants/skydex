#!/bin/sh
# Rebuilds the ecliptic 1020/1083 latent template-map measurement from the public products, in order.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_eclipticpersistencemap/run_gated.sh"
$G .venv/bin/python code/muse_eclipticpersistencemap/01_select.py
$G .venv/bin/python code/muse_eclipticpersistencemap/02_stack.py
$G .venv/bin/python code/muse_eclipticpersistencemap/03_templates.py
$G .venv/bin/python code/muse_eclipticpersistencemap/04_planted.py
$G .venv/bin/python code/muse_eclipticpersistencemap/05_fig.py
$G .venv/bin/python code/muse_eclipticpersistencemap/06_entry.py
