#!/bin/sh
# Ecliptic crosstalk coefficients (programs 1020/1083) — commands in order. Each step is a single
# worker launched through run_gated.sh (waits while 1-min load >= 40, never starts at >= 48).
set -e
cd "$(dirname "$0")/../.."
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/01_inventory.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/02_select.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/03_measure.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/03b_planted.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/04_fit.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/05_fig.py
sh code/muse_eclipticcrosstalk/run_gated.sh code/muse_eclipticcrosstalk/06_entry.py
