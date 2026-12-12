#!/bin/sh
# Skydex index (30 arcsec) and Transient Name Server (Fink mirror, 10 arcsec) cones at every vetted source, with the TNS control first.
# Uses the project tools code/skydex/match.py and code/skydex/tns_mirror.py (read-only; run code/skydex/build_index.py first).
# usage: sh code/highz/23_skydex_tns.sh  ->  work/highz/sel/cand_skydex_tns.txt
PY=.venv/bin/python; O=work/highz/sel/cand_skydex_tns.txt
{
echo "Skydex index and TNS-mirror checks, UTC $(date -u +%Y-%m-%dT%H:%M:%SZ)"
cat work/skydex_index/VERSION.txt
echo "TNS control:"
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10 2>&1 | grep -v "^#"
tail -n +2 work/highz/sel/novelty_list.csv | while IFS=, read cid ra dec rest; do
  echo "== $cid"
  $PY code/skydex/match.py $ra $dec 30 2>&1
  $PY code/skydex/tns_mirror.py cone $ra $dec 10 2>&1
done
} > $O
grep -c "^==" $O
