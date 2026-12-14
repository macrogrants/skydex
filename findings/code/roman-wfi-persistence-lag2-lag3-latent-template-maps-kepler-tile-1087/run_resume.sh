#!/bin/sh
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_lag2mapskep/run_gated.sh"
$G .venv/bin/python code/muse_lag2mapskep/03_templates.py 2
$G .venv/bin/python code/muse_lag2mapskep/03_templates.py 3
$G .venv/bin/python code/muse_lag2mapskep/03b_median.py 2
$G .venv/bin/python code/muse_lag2mapskep/03b_median.py 3
$G .venv/bin/python code/muse_lag2mapskep/03c_medmaps.py 2
$G .venv/bin/python code/muse_lag2mapskep/03c_medmaps.py 3
$G .venv/bin/python code/muse_lag2mapskep/04_planted.py 2
$G .venv/bin/python code/muse_lag2mapskep/04_planted.py 3
$G .venv/bin/python code/muse_lag2mapskep/05_fig.py
$G .venv/bin/python code/muse_lag2mapskep/06_entry.py
