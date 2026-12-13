#!/bin/sh
set -e
cd "$(dirname "$0")/../.."
.venv/bin/python code/muse_smoothdwarfs/01_inventory.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1062 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/02_bin.py 1084 primary
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/03_detect.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/04_inject.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05_pixel.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/06_secondfilter.py
sh code/muse_smoothdwarfs/gated.sh code/muse_smoothdwarfs/05b_adjudicate.py
.venv/bin/python code/muse_smoothdwarfs/07_checks.py
.venv/bin/python code/muse_smoothdwarfs/08_figs.py
.venv/bin/python code/muse_smoothdwarfs/09_make_entry.py
