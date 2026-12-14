#!/bin/sh
# Rebuilds the bulge 1054 lag-2/lag-3 latent template-map measurement from the public products, in order.
set -e
cd "./../.."
G="sh code/muse_lag2mapsbulge/run_gated.sh"
 .venv/bin/python code/muse_lag2mapsbulge/00_audit_pairs.py
 .venv/bin/python code/muse_lag2mapsbulge/01_select.py
 .venv/bin/python code/muse_lag2mapsbulge/02_stack.py
 .venv/bin/python code/muse_lag2mapsbulge/03_templates.py
 .venv/bin/python code/muse_lag2mapsbulge/04_planted.py
 .venv/bin/python code/muse_lag2mapsbulge/05_fig.py
 .venv/bin/python code/muse_lag2mapsbulge/06_entry.py
