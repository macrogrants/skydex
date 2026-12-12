#!/bin/sh
# muse_gaiaorphans pipeline, in order. Run from the project root.
# 1 computing worker; each step under nice/ionice with thread vars =1 (set inside scripts).
set -e
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/01_build_samples.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/02_gaia_query.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/03_match.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/04_triage.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/05_final_class.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/06_latent.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/07_pixels.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiaorphans/08_summary.py
