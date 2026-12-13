#!/usr/bin/env bash
# End-to-end reproducible execution pipeline for `bh_agn_offset`
# Runs single-threaded under nice -n 19 ionice -c3 with load-average gating (< 25.5).
set -euo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export BLIS_NUM_THREADS=1

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
PY="$ROOT/.venv/bin/python"

cd "$ROOT"

gate() {
  "$PY" -c "import sys; sys.path.insert(0,'agy/common'); from agy_lib import wait_for_load_gate; wait_for_load_gate(25.5, label='$1')"
}

gate "step1_catalogs"
nice -n 19 ionice -c3 "$PY" "$HERE/01_build_agn_catalogs.py"

gate "step2_channel_a"
nice -n 19 ionice -c3 "$PY" "$HERE/02_channel_a_search.py"

gate "step3_channel_b"
nice -n 19 ionice -c3 "$PY" "$HERE/03_channel_b_search.py"

gate "step4_injections_crossval"
nice -n 19 ionice -c3 "$PY" "$HERE/04_injections_and_vetting.py"

gate "step4b_forensic_vet"
nice -n 19 ionice -c3 "$PY" "$HERE/04b_forensic_vet_channel_a.py"

gate "step5_figures_skydex"
nice -n 19 ionice -c3 "$PY" "$HERE/05_make_figures_and_skydex.py"
