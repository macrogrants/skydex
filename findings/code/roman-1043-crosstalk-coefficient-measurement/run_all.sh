#!/bin/sh
# Program 1043 crosstalk coefficients — commands in order. Each step is a
# single worker launched through run_gated.sh (wait while 1-min load >= 40,
# never start at >= 48).
set -e
cd the project root
sh code/muse_1043crosstalk/run_gated.sh manifest code/muse_1043crosstalk/01_manifest.py
sh code/muse_1043crosstalk/run_gated.sh select code/muse_1043crosstalk/02_select.py
sh code/muse_1043crosstalk/run_gated.sh planted code/muse_1043crosstalk/05_planted.py
sh code/muse_1043crosstalk/run_gated.sh measure code/muse_1043crosstalk/03_measure.py
sh code/muse_1043crosstalk/run_gated.sh fit code/muse_1043crosstalk/04_fit.py
sh code/muse_1043crosstalk/run_gated.sh fig code/muse_1043crosstalk/06_fig.py
sh code/muse_1043crosstalk/run_gated.sh entry code/muse_1043crosstalk/07_entry.py
