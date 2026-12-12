#!/bin/sh
# muse_bcgenvelope chain. Run from the project root.
# Each computing step is ONE worker; re-check the 1-min load before every
# launch and do not start at load >= 27. Scripts set single-thread env vars.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "load gate: $L (launch only below 27)"
  awk -v l="$L" 'BEGIN{exit !(l < 27)}' || { echo "load gate closed, not launching $*"; exit 1; }
}
PY=".venv/bin/python"
gate; nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/00_setup.py
for P in 1061 1062 1084 1049; do
  gate; nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/01_build.py $P
done
for P in 1061 1062 1084 1049; do
  gate; nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/02_profiles.py $P
done
for P in 1061 1062 1084 1049; do
  gate; nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/03_inject.py $P
done
gate; nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/04_final.py
nice -n 19 ionice -c3 $PY code/muse_bcgenvelope/05_make_entry.py
echo "chain done; delete work/muse_bcgenvelope/cache after verifying outputs, then report du"
