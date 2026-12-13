#!/bin/sh
# Gated sequential runner (1 worker, load<27 per launch). See 00_gated_run.py.
set -e
cd "$(dirname "$0")/../.."
exec .venv/bin/python code/muse_lmcflares/00_gated_run.py
