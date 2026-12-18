#!/bin/sh
set -e
cd the project root
sh code/muse_1043crosstalk/run_gated.sh manifest code/muse_1043crosstalk/01_manifest.py > work/muse_1043crosstalk/manifest.log 2>&1
sh code/muse_1043crosstalk/run_gated.sh select code/muse_1043crosstalk/02_select.py > work/muse_1043crosstalk/select.log 2>&1
sh code/muse_1043crosstalk/run_gated.sh planted code/muse_1043crosstalk/05_planted.py > work/muse_1043crosstalk/planted.log 2>&1
sh code/muse_1043crosstalk/run_gated.sh measure code/muse_1043crosstalk/03_measure.py > work/muse_1043crosstalk/measure.log 2>&1
echo CHAIN_DONE >> work/muse_1043crosstalk/measure.log
