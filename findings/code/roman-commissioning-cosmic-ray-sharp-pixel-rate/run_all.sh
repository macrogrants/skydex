#!/bin/sh
# muse_cosmicrate rebuild in order. Census chunks are gated on 1-min load <27
# inside 11_census.py (exit 3 if the gate trips; rerun resumes from saved npz).
set -e
P=.venv/bin/python
$P code/muse_cosmicrate/03_pilot_metrics.py
$P code/muse_cosmicrate/05_pilot_both.py
$P code/muse_cosmicrate/07_planted.py
$P code/muse_cosmicrate/11_census.py deepA
$P code/muse_cosmicrate/11_census.py deepB
$P code/muse_cosmicrate/11_census.py highA
$P code/muse_cosmicrate/11_census.py highB
$P code/muse_cosmicrate/12_analyze.py
$P code/muse_cosmicrate/13_catrows.py
$P code/muse_cosmicrate/14_analysis2.py
$P code/muse_cosmicrate/15_figs.py
$P code/muse_cosmicrate/16_make_entry.py
$P code/muse_cosmicrate/17_jumpsplit.py
