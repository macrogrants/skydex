#!/bin/bash
# Everything for a field added on 2026-12-12 (nep1042, gap1089, std1009), from finished stamps to classification, one process at a time
# except the catalogue checks (4 at once, the politeness limit).  Every new process is started only after gate (gate_lib.sh).
# usage: run_new_field.sh <field>      (01_sample.py and the stamp queue must have been started; this waits for the stamps)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd the project root; f=$1; PY="nice -n 19 ionice -c3 .venv/bin/python"; LOG=work/tde/logs; D=work/tde/$f
. code/tde/gate_lib.sh
while pgrep -u $(id -u) -f "02_stamps.py $f " > /dev/null || pgrep -u $(id -u) -f "run_stamps_queue.sh .*$f" > /dev/null; do sleep 30; done
echo "$(date -u +%FT%TZ) $f stamps finished" >> $LOG/chain.log
gate; $PY code/tde/x03_fieldcats.py $f > $LOG/fieldcats_$f.log 2>&1
gate; code/tde/run_field_analysis.sh $f > $LOG/analysis_$f.out 2>&1
gate; code/tde/run_field_cands_internal.sh $f > $LOG/cands_$f.out 2>&1
$PY - <<PYEOF
import pandas as pd
c = pd.read_csv("$D/cand_positions.csv", dtype={"id": str})
for i in range(4): c.iloc[i::4].to_csv("$D/ext/pos_part%d.csv" % i, index=False)
PYEOF
pids=""
for i in 0 1 2 3; do gate; $PY code/tde/x01_external.py $D/ext/pos_part$i.csv $D/ext/p$i > $LOG/ext_${f}_$i.log 2>&1 & pids="$pids $!"; sleep 5; done
wait $pids
$PY - <<PYEOF
import pandas as pd, glob, shutil, os
D = "$D/ext/"; S = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(D + "p?/external_summary.csv"))]); S.to_csv(D + "external_summary.csv", index=False)
for p in glob.glob(D + "p?/*_external.txt"): shutil.copy(p, D + os.path.basename(p))
PYEOF
gate; $PY code/tde/12_classify.py $f > $LOG/classify_$f.log 2>&1
gate; $PY code/tde/30_var_select.py $f > $LOG/varsel_$f.log 2>&1
$PY - <<PYEOF
import pandas as pd, os
o = set(pd.read_csv("$D/classification.csv").oid)
if os.path.exists("$D/var_list.csv") and os.path.getsize("$D/var_list.csv") > 5: o |= set(pd.read_csv("$D/var_list.csv").oid)
pd.DataFrame(dict(oid=sorted(o))).to_csv("$D/recheck_oids.csv", index=False)
PYEOF
gate; $PY code/tde/23_pixtest.py $f --stamps stamps > $LOG/pixtest_$f.log 2>&1
echo "$(date -u +%FT%TZ) $f new-field chain done" >> $LOG/chain.log
