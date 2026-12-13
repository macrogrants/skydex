#!/bin/sh
set -e
cd "$(dirname "$0")/../.."
# muse_smoothpfsc (wave-7): full-footprint PFAC smoothed LSB dwarf extension.
# Tile slices partition footprint.csv (918 cells, indices 0..918) in order;
# 02_tile.py is resumable per cell (completed parts are skipped).
.venv/bin/python code/muse_smoothpfsc/01_inventory.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/02_tile.py 0 918
.venv/bin/python code/muse_smoothpfsc/03_aggregate.py
.venv/bin/python code/muse_smoothpfsc/04_crosscheck_wave6.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/05_secondfilter.py
.venv/bin/python code/muse_smoothpfsc/05b_adjudicate.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/10_unique.py
.venv/bin/python code/muse_smoothpfsc/06_checks.py
.venv/bin/python code/muse_smoothpfsc/11_adjudicate_final.py
.venv/bin/python code/muse_smoothpfsc/07_figs.py
sh code/muse_smoothpfsc/gated.sh code/muse_smoothpfsc/08_inject_subset.py
.venv/bin/python code/muse_smoothpfsc/09_make_entry.py
