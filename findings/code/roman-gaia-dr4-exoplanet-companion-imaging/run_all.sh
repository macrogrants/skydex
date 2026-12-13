#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "${1:-}" == "--offline-verify" ]]; then
    python3 "${SCRIPT_DIR}/verify_offline.py"
    exit 0
fi
echo "Running offline verification of bundled Roman x Gaia DR4 exoplanet companion tables..."
python3 "${SCRIPT_DIR}/verify_offline.py"
