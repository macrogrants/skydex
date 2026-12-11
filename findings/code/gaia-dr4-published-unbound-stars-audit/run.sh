#!/bin/sh
# Requires python3 with numpy, scipy, astropy, pyvo, galpy. First run builds the McMillan17 potential grid (~10 min).
set -e
cd "$(dirname "$0")"
python3 audit.py
