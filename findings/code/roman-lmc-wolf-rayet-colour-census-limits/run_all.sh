#!/bin/sh
set -e
cd the project root
./code/muse_lmcwr/gated.sh work/muse_lmcwr/00_stepzero.log .venv/bin/python code/muse_lmcwr/00_stepzero.py
test -f work/muse_lmcwr/RULES.md || { echo "RULES.md must be frozen before counting"; exit 1; }
./code/muse_lmcwr/gated.sh work/muse_lmcwr/01_select.log .venv/bin/python code/muse_lmcwr/01_select.py
./code/muse_lmcwr/gated.sh work/muse_lmcwr/02_pixel.log .venv/bin/python code/muse_lmcwr/02_pixel.py
./code/muse_lmcwr/gated.sh work/muse_lmcwr/03_disposition.log .venv/bin/python code/muse_lmcwr/03_disposition.py
./code/muse_lmcwr/gated.sh work/muse_lmcwr/04_figures.log .venv/bin/python code/muse_lmcwr/04_figures.py
./code/muse_lmcwr/gated.sh work/muse_lmcwr/05_entry.log .venv/bin/python code/muse_lmcwr/05_entry.py
