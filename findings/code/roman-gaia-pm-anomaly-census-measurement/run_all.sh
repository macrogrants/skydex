#!/bin/sh
# muse_astrompm pipeline. Load gate: every worker starts only while 1-min load <27 (checked in the shell before each python run).
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || cd the project root
gate() { L=$(cut -d" " -f1 /proc/loadavg); awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load $L >=27: not starting" >&2; exit 1; }; }
run() { gate; nice -n 19 ionice -c3 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 .venv/bin/python "$@"; }
run code/muse_astrompm/01_audit.py
run code/muse_astrompm/02_canary.py
run code/muse_astrompm/03_main.py
run code/muse_astrompm/04_inspect.py
run code/muse_astrompm/05_pixel.py
run code/muse_astrompm/06_figs.py
.venv/bin/python code/muse_astrompm/09_fill_pixel.py
.venv/bin/python code/muse_astrompm/07_bundle.py
echo "pipeline done (stage with 08_stage.sh)"
