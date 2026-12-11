#!/bin/bash
# 100-150 pc shell, one chain (adapted from the 50-100 pc shell.sh). usage: shell.sh <chain_id> <block> [<block> ...]
cd "$(dirname "$0")"
CH=$1; shift
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="python3"; export PM_FLOOR=20
for b in "$@"; do
  T=s150_b$b; P=raw/prim_150pc_b$b.fits; C=raw/cw_$T
  [ -f $P ] || continue
  [ -f res/${T}.done ] && continue
  [ -f STOP_SHELL ] && { echo "[$CH] STOP file"; exit 0; }
  NOW=$(date +%H%M); if [ "$NOW" -ge 2230 ]; then echo "[$CH] TIME BOX reached $(date +%T)"; exit 0; fi
  FREE=$(df -m . | tail -1 | awk '{print $4}'); if [ "$FREE" -lt 2000 ]; then echo "[$CH] STOP low disk $FREE MB"; exit 1; fi
  USED=$(du -sm . | awk '{print $1}'); if [ "$USED" -gt 380 ]; then echo "[$CH] STOP work dir $USED MB"; exit 1; fi
  echo "[$CH] BLOCK $b start $(date +%T)"
  OK=0; for try in 1 2 3; do
    $PY code/02_catwise.py $P $C > res/dl_${T}.log 2>&1; tail -1 res/dl_${T}.log | grep -q DONE && { OK=1; break; }
    echo "[$CH b$b] CatWISE download failed (try $try): $(grep -v -i warn res/dl_${T}.log | tail -1 | cut -c1-120)"; sleep 120
  done
  [ $OK = 1 ] || { echo "[$CH b$b] SKIPPED: CatWISE download failed 3 times"; continue; }
  $PY code/03_match.py $P $C res/$T 2>&1 | grep -v -i "warn\|self-match" | sed "s/^/[$CH b$b] /"
  for k in cand ctrl; do [ -s res/${T}_$k.csv ] && $PY code/05_refine.py res/${T}_$k.csv res/${T}_${k}_ref.csv 2>&1 | grep -v -i "warn\|chunk" | sed "s/^/[$CH b$b $k] /"; done
  $PY - <<PY 2>&1 | grep -v -i warn | sed "s/^/[$CH b$b] /"
from astropy.table import Table
import os
for k,o in (("cand","real"),("ctrl","ctrl")):
    f="res/${T}_%s_ref.csv"%k
    if not os.path.exists(f): print(o,0,0.0); continue
    t=Table.read(f)
    if len(t)==0 or "gaia_veto" not in t.colnames: print(o,0,0.0); continue
    t=t[[str(x)!="True" for x in t["gaia_veto"]]]; t.write("res/${T}_%s_surv.csv"%o,overwrite=True); print(o,len(t),round(float(sum(t["weight"])),1))
PY
  python3 -c "import astropy.table as a; t=a.Table.read('$P'); open('res/${T}_pids.txt','w').write('\n'.join(str(x) for x in t['pid']))" 2>/dev/null
  rm -rf $C
  for k in real ctrl; do
    [ -s res/${T}_${k}_surv.csv ] || continue
    $PY code/07_followup.py res/${T}_${k}_surv.csv res/fu_${T}_$k > res/fu_${T}_$k.log 2>&1
    echo "[$CH b$b $k] $($PY code/10_evaluate.py res/${T}_${k}_surv.csv res/fu_${T}_$k code/ucd_sequence.json res/${T}_${k}_eval.csv 2>&1 | grep evaluated)"
  done
  [ -s res/${T}_real_surv.csv ] && $PY code/11_simbad.py res/${T}_real_surv.csv res/${T}_real_simbad.tsv > /dev/null 2>&1
  touch res/${T}.done; echo "[$CH] BLOCK $b done $(date +%T)"
done
echo "[$CH] SHELL_CHAIN_DONE $(date +%T)"
