#!/bin/zsh
# 1 worker at a time; every launch only while 1-min load < 27 (task gate, rechecked per launch).
# Run from the project root (paths below are relative to it).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate_launch() {
  while true; do
    load=$(cut -d" " -f1 /proc/loadavg)
    ok=$(awk -v l="$load" 'BEGIN{print (l<27)?1:0}')
    if [ "$ok" = "1" ]; then echo "launch load=$load $*"; break; fi
    echo "gate wait load=$load"; sleep 45
  done
  nice -n 19 ionice -c3 "$@"
}
gate_launch .venv/bin/python code/muse_photrepeat/00_audit.py
gate_launch .venv/bin/python code/muse_photrepeat/01_measure.py
gate_launch .venv/bin/python code/muse_photrepeat/02_figs_summary.py
gate_launch .venv/bin/python code/muse_photrepeat/03_make_entry.py
