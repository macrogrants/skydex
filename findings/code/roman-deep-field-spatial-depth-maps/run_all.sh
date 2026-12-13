#!/bin/sh
# muse_depthmaps reproduce pipeline (in order). One worker; every script sets
# thread variables to 1 before numeric imports and is run nice/ionice here.
# Load gate (<27 to start a heavy step, nothing at >=32) is enforced inside
# 05/05b per download; check /proc/loadavg before launching this file and
# between steps on a busy machine. L3 frames are deleted inside 05/05b.
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
nice -n 19 ionice -c3 $PY code/muse_depthmaps/03_inventory_keys.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/01_calibration.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/02_build_depths.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/04_stats.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/05_l3sample.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/05b_l3sample.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/06_figs.py
nice -n 19 ionice -c3 $PY code/muse_depthmaps/07_make_entry.py
