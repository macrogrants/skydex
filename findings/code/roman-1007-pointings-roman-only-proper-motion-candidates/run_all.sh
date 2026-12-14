#!/bin/sh
set -e
# run from the project root; 1 worker; gate refuses at load>=40 (never start >=48)
gate() { L=$(cut -d" " -f1 /proc/loadavg); if awk "BEGIN{exit !($L<40)}"; then echo "load $L OK"; else echo "load $L >=40, refusing worker" >&2; exit 1; fi; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/00_audit.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/01_fetch.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/02_build.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/03_pmfit.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/04_controls.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/05_gaia.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/06_checks.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/07_pixel.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_1007pmroman/08_figs_entry.py
echo "pipeline done; stage with skydex/muse_1007pmroman/stage_muse_1007pmroman.sh into a scratch checkout, run the planted-path test, then the offline validator"
