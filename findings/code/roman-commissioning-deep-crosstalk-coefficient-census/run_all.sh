#!/bin/sh
# Deep-field crosstalk coefficient census (1049/1062/1084) -- commands in order. Each step is a single
# worker launched through gated_run.py (waits while 1-min load >= 40, never starts >= 48).
set -e
cd "$(dirname "$0")/../.."
run() {
  .venv/bin/python code/muse_commissioningcrosstalk/gated_run.py .venv/bin/python "$1"
}
run code/muse_commissioningcrosstalk/01_manifest.py
run code/muse_commissioningcrosstalk/02_select.py
run code/muse_commissioningcrosstalk/02b_summary.py
run code/muse_commissioningcrosstalk/03_measure.py
run code/muse_commissioningcrosstalk/05_planted.py
run code/muse_commissioningcrosstalk/04_fit.py
run code/muse_commissioningcrosstalk/06_fig.py
run code/muse_commissioningcrosstalk/07_entry.py
