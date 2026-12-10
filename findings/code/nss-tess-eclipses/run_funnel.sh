#!/bin/bash
# Full funnel, incremental (vetting, Villanova, difference images are cached). Usage: run_funnel.sh [pmax_days] [tier]
set -e
PY=./venv/bin/python
$PY 04_select.py ${1:-1e9} $2 | head -14
$PY 07_known_bulk.py | tail -2
$PY 08_funnel.py cands
$PY inc.py todo cands.csv vet.csv cands_todo.csv
[ -f cands_todo.csv ] && $PY 06_vet.py cands_todo.csv vet_new.csv 2 && $PY inc.py merge vet.csv vet_new.csv
$PY 08_funnel.py ctrl
$PY inc.py todo cands_ctrl.csv vet_ctrl.csv ctrl_todo.csv
[ -f ctrl_todo.csv ] && INVERT=1 $PY 06_vet.py ctrl_todo.csv vet_ctrl_new.csv 2 && $PY inc.py merge vet_ctrl.csv vet_ctrl_new.csv
$PY 07_known_bulk.py control | tail -1
$PY 08_funnel.py apply vet_ctrl.csv
# the control hits go through the same second known-object pass, so real and control counts compare like with like
$PY 09a_gaia_dr4.py pre_survivors_ctrl.csv dr4_ctrl.csv | tail -1
$PY 09b_simbad.py pre_survivors_ctrl.csv simbad_ctrl.csv | tail -1
$PY 10_known2.py pre_survivors_ctrl.csv dr4_ctrl.csv simbad_ctrl.csv known2_ctrl.csv | tail -2
$PY 08_funnel.py apply
$PY 09a_gaia_dr4.py pre_survivors.csv dr4.csv | tail -4
$PY 09b_simbad.py pre_survivors.csv simbad.csv | tail -2
$PY 10_known2.py pre_survivors.csv dr4.csv simbad.csv | tail -3
$PY - <<'PYEOF'
import csv
k = {r["tic"]: r for r in csv.DictReader(open("known2.csv"))}
rows = [r for r in csv.DictReader(open("pre_survivors.csv")) if r["tic"] in k and not k[r["tic"]]["known2"] and not k[r["tic"]]["lookup_errors"]]
w = csv.DictWriter(open("unknown2.csv", "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("unknown after second pass ->unknown2.csv", len(rows))
PYEOF
$PY inc.py todo unknown2.csv diff.csv diff_todo.csv
[ -f diff_todo.csv ] && $PY 06_vet.py diff_todo.csv diff_new.csv 3 diff && $PY inc.py merge diff.csv diff_new.csv
echo funnel done
