#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { L=$(cut -d" " -f1 /proc/loadavg); if ! awk "BEGIN{exit !($L<40)}"; then echo "GATE_HOLD load=$L" >&2; exit 75; fi; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/00_audit.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/01_build_screen.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/02_controls_inject.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/03_pixel.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/03b_visual_override.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/04_disposition.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_kepcolvar/05_figs_entry.py
