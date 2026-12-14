#!/bin/sh
# Stack launcher: resumes 02_stack.py (per-image files skipped if present); restarts only
# after the load gate (wait while 1-min load >=40, never start at >=48).
set -e
cd "$(dirname "$0")/../.."
while :; do
  sh code/muse_lag6maps1007/run_gated.sh .venv/bin/python code/muse_lag6maps1007/02_stack.py >> work/muse_lag6maps1007/02_stack.log 2>&1
  rc=$?
  if [ $rc -eq 0 ]; then break; fi
  echo "02_stack rc=$rc at $(date -u +%FT%TZ), relaunching after gate" >> work/muse_lag6maps1007/02_stack.log
done
