#!/bin/bash
# 50-100 pc shell, one chain. usage: shell.sh <chain_id> <block> [<block> ...]   (blocks are two-digit strings)
CH=$1; shift
PY="python3"; export PM_FLOOR=20
for b in "$@"; do
  T=s100_b$b; P=raw/prim_100pc_b$b.fits; C=raw/cw_$T
  [ -f $P ] || continue
  [ -f res/${T}.done ] && continue
  [ -f STOP_SHELL ] && { echo "[$CH] STOP file"; exit 0; }
  FREE=$(df -m . | tail -1 | awk '{print $4}'); if [ "$FREE" -lt 1500 ]; then echo "[$CH] STOP low disk $FREE MB"; exit 1; fi
  echo "[$CH] BLOCK $b start $(date +%T)"
  $PY code/02_catwise.py $P $C 2>&1 | grep -v -i warn | tail -1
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
