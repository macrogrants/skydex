#!/bin/zsh
# muse_eclipticwidebin pipeline. Run from the project root on kurn.
# 1 computing worker; each step gated: wait while 1-min load >=40, never start >=48.
set -e
G=code/muse_eclipticwidebin/gated.sh
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/00_canary.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/01_pool.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/02_pairs.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/03_rank.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/04_checks.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/05_pixels.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/05b_montage.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/06_figs.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/07_entry.py
$G work/muse_eclipticwidebin/chain.log .venv/bin/python code/muse_eclipticwidebin/08_bundle.py
echo RUN_ALL_DONE
