#!/bin/sh
# LMC WFI crosstalk coefficients (programs 1006/1018) — commands in order. Each step is a single
# worker launched through run_gated.sh (waits while 1-min load >= 40, never starts >= 48).
set -e
cd the project root
sh code/muse_lmccrosstalk/run_gated.sh inventory code/muse_lmccrosstalk/01_inventory.py
sh code/muse_lmccrosstalk/run_gated.sh select code/muse_lmccrosstalk/02_select.py
sh code/muse_lmccrosstalk/run_gated.sh measure code/muse_lmccrosstalk/03_measure.py
sh code/muse_lmccrosstalk/run_gated.sh planted code/muse_lmccrosstalk/03b_planted.py
sh code/muse_lmccrosstalk/run_gated.sh fit code/muse_lmccrosstalk/04_fit.py
sh code/muse_lmccrosstalk/run_gated.sh fig code/muse_lmccrosstalk/05_fig.py
sh code/muse_lmccrosstalk/run_gated.sh entry code/muse_lmccrosstalk/06_entry.py
