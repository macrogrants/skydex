#!/bin/sh
set -e
# from the project root; each step is single-threaded (env set inside scripts)
.venv/bin/python code/muse_flare/01_screen.py
.venv/bin/python code/muse_flare/02_inject.py
.venv/bin/python code/muse_flare/03_pixel_latent.py
.venv/bin/python code/muse_flare/04_catalogues.py
.venv/bin/python code/muse_flare/05_figures_summary.py
.venv/bin/python code/muse_flare/06_make_entry.py
