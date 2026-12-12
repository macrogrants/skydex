#!/bin/zsh
# run from the project root (relative paths below)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
LOG=work/muse_ghostcensus/chain3.log
gate_and_run() {
  local name="$1"; shift
  while true; do
    load=$(cut -d" " -f1 /proc/loadavg)
    big=$(printf "%.0f" "$load")
    echo "[gate] $(date -u +%FT%TZ) before $name load=$load" >> "$LOG"
    if (( big < 27 )); then break; fi
    sleep 20
  done
  echo "[run] $(date -u +%FT%TZ) $name : $*" >> "$LOG"
  nice -n 19 ionice -c3 "$@" >> "$LOG" 2>&1 &
  pid=$!
  sleep 60
  echo "[ps after 60s for $name pid $pid]" >> "$LOG"
  ps -o pid,pcpu,nlwp,args -p $pid >> "$LOG" 2>&1 || true
  wait $pid; rc=$?
  echo "[done] $name rc=$rc $(date -u +%FT%TZ)" >> "$LOG"
  return $rc
}
gate_and_run 03_summary .venv/bin/python code/muse_ghostcensus/03_summary.py || exit 1
gate_and_run 04_checks .venv/bin/python code/muse_ghostcensus/04_catalogue_checks.py || exit 1
gate_and_run 05_cutouts .venv/bin/python code/muse_ghostcensus/05_cutouts_verify.py || exit 1
gate_and_run 06_disposition .venv/bin/python code/muse_ghostcensus/06_disposition.py || exit 1
gate_and_run 07_entry .venv/bin/python code/muse_ghostcensus/07_make_entry.py || exit 1
echo "[chain complete] $(date -u +%FT%TZ)" >> "$LOG"
