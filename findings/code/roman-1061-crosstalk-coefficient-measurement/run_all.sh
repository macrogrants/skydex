#!/bin/sh
# 1061 crosstalk (program 1061 only) -- commands in order. Each step is a single
# worker launched through gated_run.py (waits while 1-min load >= 40, never starts >= 48).
set -e
cd "$(dirname "$0")/../.."
run() {
  .venv/bin/python code/muse_1061crosstalk/gated_run.py .venv/bin/python "$1"
}
run code/muse_1061crosstalk/01_manifest.py
run code/muse_1061crosstalk/02_select.py
run code/muse_1061crosstalk/03_measure.py
run code/muse_1061crosstalk/05_planted.py
run code/muse_1061crosstalk/04_fit.py
run code/muse_1061crosstalk/06_fig.py
run code/muse_1061crosstalk/07_entry.py
