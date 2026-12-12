#!/bin/sh
set -e
# Run from the project root.
L=work/muse_cirrus/logs/gate.log
sh code/muse_cirrus/gated.sh $L .venv/bin/python code/muse_cirrus/01_inventory.py
sh code/muse_cirrus/gated.sh $L .venv/bin/python code/muse_cirrus/02_detect.py
sh code/muse_cirrus/gated.sh $L .venv/bin/python code/muse_cirrus/03_inject.py
sh code/muse_cirrus/gated.sh $L .venv/bin/python code/muse_cirrus/04_pixel.py
sh code/muse_cirrus/gated.sh $L .venv/bin/python code/muse_cirrus/05_second.py
.venv/bin/python code/muse_cirrus/06_checks.py
.venv/bin/python code/muse_cirrus/07_figs.py
.venv/bin/python code/muse_cirrus/09_make_entry.py
