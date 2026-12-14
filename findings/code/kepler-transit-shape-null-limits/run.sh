#!/bin/sh
# Kepler transit-shape search. Run from this directory. usage: sh run.sh [select|controls|search|all]
# Needs KEPLER_TABLES and KEPLER_CACHE (see README.md) for `select` and `controls`; `search` uses data/targets.csv and streams MAST (about 25 MB per star).
set -e
export PYTHONPATH="$PWD:$PYTHONPATH"
PY="${PY:-python3}"
step="${1:-all}"
if [ "$step" = select ] || [ "$step" = all ]; then nice -n 15 $PY scripts/select_targets.py; fi
if [ "$step" = controls ] || [ "$step" = all ]; then
  nice -n 15 $PY scripts/controls_driver.py null 300
  nice -n 15 $PY scripts/controls_driver.py inject 40
fi
if [ "$step" = search ] || [ "$step" = all ]; then
  nice -n 15 $PY -c "
from lane import pipeline as P
import json
out = []
for k in P.shards():
    out += P.process_shard(k)
    print(k, flush=True)
json.dump(out, open('results/candidates_rerun.json', 'w'), default=float)
"
fi
