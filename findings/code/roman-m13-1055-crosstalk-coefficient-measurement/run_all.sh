#!/bin/sh
# Run from the project root. Every compute step goes through the load gate
# (wait while 1-minute load >= 40, never start at >= 48), 1 worker at a time.
set -e
cd "$(dirname "$0")/../.."
G="sh code/muse_m13crosstalk/run_gated.sh"
$G select    .venv/bin/python code/muse_m13crosstalk/01_select.py
$G measure   .venv/bin/python code/muse_m13crosstalk/02_measure.py
$G planted   .venv/bin/python code/muse_m13crosstalk/03_planted.py
$G fit       .venv/bin/python code/muse_m13crosstalk/04_fit.py
$G figures   .venv/bin/python code/muse_m13crosstalk/05_fig.py
$G entry     .venv/bin/python code/muse_m13crosstalk/06_entry.py
