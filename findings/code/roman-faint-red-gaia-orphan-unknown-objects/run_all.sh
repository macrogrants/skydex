#!/bin/sh
# muse_romanredorphan pipeline, in order. Run from the project root.
# 1 computing worker; each step under nice/ionice with thread vars =1 (set inside scripts).
# RULES.md + thresholds.json in work/muse_romanredorphan/ were frozen after
# 00_stepzero and before 02_match_select; do not edit thresholds after selection.
set -e
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/00_stepzero.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/01_lmc_gaia_query.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/02_match_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/03_cones.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/03b_skydex.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/04_pixels_deep.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/05_pixels_lmc.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/06_verdicts_fig.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_romanredorphan/07_draft.py
