#!/bin/sh
# Gated sequential chain: 1 worker, start each only while 1-min load <40, never >=48.
set -e
cd "$(dirname "$0")/../.."
gate() {
  if [ -r /proc/loadavg ]; then L=$(cut -d" " -f1 /proc/loadavg);
  else L=$(sysctl -n vm.loadavg | awk '{print $2}'); fi
  BAD=$(awk -v l="$L" 'BEGIN{print (l>=40)}')
  if [ "$BAD" = "1" ]; then echo "load gate hold: $L (>=40; never start at >=48)" >&2; exit 3; fi
  echo "load gate ok: $L"
}
run() {
  gate
  if command -v ionice >/dev/null 2>&1; then
    nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1"
  else
    nice -n 19 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$1"
  fi
}
run code/muse_1026orphan/00_stepzero.py
run code/muse_1026orphan/01_build_parent.py
run code/muse_1026orphan/02_gaia_fetch.py
run code/muse_1026orphan/02b_gaia_dr4_retry.py
run code/muse_1026orphan/03_match.py
run code/muse_1026orphan/04_select.py
run code/muse_1026orphan/05_pixels.py
run code/muse_1026orphan/05b_pixels_retry.py
run code/muse_1026orphan/05c_visual.py
run code/muse_1026orphan/06_cones.py
# Skydex dedupe (match.py --csv; stdout kept for the tables bundle):
gate
nice -n 19 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/skydex/match.py --csv work/muse_1026orphan/finalists_pixel.csv --ra-col ra --dec-col dec --id-col rid --radius 10 --out work/muse_1026orphan/skydex_matches.csv > work/muse_1026orphan/skydex_stdout.txt 2>&1 || true
gate
nice -n 19 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python code/skydex/match.py --program 1026 >> work/muse_1026orphan/skydex_stdout.txt 2>&1 || true
run code/muse_1026orphan/07_figs.py
run code/muse_1026orphan/08_verdicts.py
run code/muse_1026orphan/09_draft.py
echo DONE
