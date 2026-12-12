#!/bin/sh
set -e
.venv/bin/python code/muse_satclumps/01_build.py 1049
.venv/bin/python code/muse_satclumps/01_build.py 1062
.venv/bin/python code/muse_satclumps/02_search.py 1049
.venv/bin/python code/muse_satclumps/02_search.py 1062
.venv/bin/python code/muse_satclumps/03_inject.py 1049
.venv/bin/python code/muse_satclumps/03_inject.py 1062
.venv/bin/python code/muse_satclumps/05_checks.py
.venv/bin/python code/muse_satclumps/04_pixel.py 1049 0 1
.venv/bin/python code/muse_satclumps/04_pixel.py 1062 0 47
.venv/bin/python code/muse_satclumps/06_sheets.py
.venv/bin/python code/muse_satclumps/07_figures.py
.venv/bin/python code/muse_satclumps/08_make_entry.py
