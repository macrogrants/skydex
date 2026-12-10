#!/bin/sh
# Selection, catalogue triage and pixel vetting for one streamed sector. Usage: proc_sector.sh <sector> <dir with results.csv, meta.csv>
# Run from the code directory; works in ./p<sector>. Every lookup and every vetted star is cached, so re-running only does new hits.
set -e
S=$1; SRC=$(cd "$2" && pwd); HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HERE/p$S"; cd "$HERE/p$S"
for f in "$HERE"/*.py "$HERE/venv"; do ln -sfn "$f" .; done
mkdir -p known_cache wide_cache kostov_cache vet lc
PY=./venv/bin/python
$PY 22_select_stream.py $S "$SRC" > select.log 2>&1; tail -1 select.log
cp hits.csv hits_all.csv
$PY -c 'import pandas as pd; h=pd.read_csv("hits_all.csv"); h[(h.cls=="periodic") & h.chunk.notna()].to_csv("hits.csv", index=False)'
$PY 05_known_hits.py hits.csv known_hits.csv | tail -1
rm -f wide.csv kostov.csv
$PY 08_triage.py hits.csv known_hits.csv > /dev/null
$PY 05b_wide.py queue.csv wide.csv | tail -1
$PY 08_triage.py hits.csv known_hits.csv > /dev/null
$PY 05c_kostov.py queue.csv kostov.csv | tail -1
$PY 08_triage.py hits.csv known_hits.csv
D6_SECTOR=$S $PY 06_vet.py queue.csv 1 > vet.log 2>&1
$PY 10_assemble.py queue.csv
