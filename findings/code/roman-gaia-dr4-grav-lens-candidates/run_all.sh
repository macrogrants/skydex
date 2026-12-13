#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PY="${PYTHON:-python3}"
if [[ "${1:-}" == "--offline-verify" ]]; then
    "${PY}" "${DIR}/verify_offline.py"
    exit 0
fi

echo "Running deterministic offline verification on bundled Roman x Gaia DR4 gravitational-lens tables..."
"${PY}" "${DIR}/verify_offline.py"
