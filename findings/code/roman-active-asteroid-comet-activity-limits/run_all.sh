#!/usr/bin/env sh
# Reproducible execution order for the Roman WFI Active-Asteroid & Fresh-Comet Activity Search.
# Run from the workspace root containing the Roman public index and .venv/bin/python.
set -eu

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1

PY="${PYTHON:-.venv/bin/python}"
CODE_DIR="${CODE_DIR:-agy/comets_new/code}"
WORK_DIR="${WORK_DIR:-agy/comets_new/work}"

# 1. Channel B (complete JPL SBDB + live MPC comets/ISOs) & Channel A1 (Centaurs, MBCs, T_J < 2.8) across all 53 programs
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/01_channelB_and_A1_sweep.py"

# 2. Channel A2: JPL sb_ident at Roman's exact L2 state across near-ecliptic stares + blind 1083 tracklets
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/02_channelA2_ecliptic_movers.py"

# 3. Assemble unified master target table with JPL SBDB dynamical classes & exact solar geometry
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/02b_build_master_targets.py"

# 4. Motion-convolved PSF & tail-wedge coma search + C/2024 R4 positive control + 720 synthetic 1/r injections
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/03_coma_engine.py" \
  --posctrl \
  --targets "$WORK_DIR/master_targets.csv" \
  --out "$WORK_DIR/master_coma_measurements.csv" \
  --inject-first

# 5. Off-epoch Roman L2 background-galaxy veto, Legacy DR10/PS1 checks, persistence check, and Skydex cross-match
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/04_vet_candidates.py" \
  --in "$WORK_DIR/candidates_to_vet.csv" \
  --out "$WORK_DIR/candidates_vetted.csv"

# 6. romancal JUMP_DET (0x0004) core-suppression benchmark & 2025-2026 comet / 3I/ATLAS closest-approach check
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/05_jumpdet_and_remaining_check.py"

# 7. Generate publication .webp figures (<= 150 KB each) and bundled summary tables
nice -n 19 ionice -c3 "$PY" "$CODE_DIR/06_make_figures_and_tables.py"
