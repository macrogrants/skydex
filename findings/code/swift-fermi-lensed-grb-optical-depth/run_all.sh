#!/usr/bin/env bash
set -euo pipefail

# Reproducible standalone verification of the Swift-BAT x Fermi-GBM lensed-GRB search
# and strong-lensing optical-depth limits from bundled machine-readable products.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$SCRIPT_DIR/verify_optical_depth.py"
