#!/bin/sh
# Gated sequential runner (1 worker, load<40 per launch, never >=48). See 00_gated_run.py.
set -e
cd "$(dirname "$0")/../.."
exec .venv/bin/python code/muse_m13flare/00_gated_run.py all
