#!/bin/sh
# Post-processing chain (stages 3-4, literature, SIMBAD) on whatever boxes are finished.
cd "$(dirname "$0")"
/usr/bin/python3 code/02_stage.py ${RAW:-raw,raw_nullcc} res boxes.txt 2>&1 | grep -v -i warn
/usr/bin/python3 code/03_motion.py res/stage3.csv res 2>&1 | grep -v -i warn | tail -1
/usr/bin/python3 code/06_lit.py res/stage4.csv lists ../d1/code res/stage4_lit.csv 2>&1 | grep -v -i warn | head -1
/usr/bin/python3 - <<'PY'
import csv
r=[x for x in csv.DictReader(open('res/stage4_lit.csv')) if (x['confirmed']=='1' or x['confirmed_C']=='1')]
old={x['source_name']:x for x in csv.DictReader(open('res/simbad.csv'))} if __import__('os').path.exists('res/simbad.csv') else {}
new=[x for x in r if x['source_name'] not in old or old[x['source_name']]['simbad_status']!='ok']
w=csv.DictWriter(open('res/conf_in.csv','w',newline=''),fieldnames=list(r[0].keys())); w.writeheader(); w.writerows(new)
PY
cp res/simbad.csv res/simbad_prev.csv 2>/dev/null
/usr/bin/python3 code/08_simbad.py res/conf_in.csv res/simbad_new.csv 2>&1 | grep -c "'ok'"
/usr/bin/python3 - <<'PY'
import csv,os
rows={}
for f in ('res/simbad_prev.csv','res/simbad_new.csv'):
    if os.path.exists(f):
        for x in csv.DictReader(open(f)): rows[x['source_name']]=x
w=csv.DictWriter(open('res/simbad.csv','w',newline=''),fieldnames=list(next(iter(rows.values())).keys())); w.writeheader(); w.writerows(rows.values())
PY
/usr/bin/python3 code/10_report.py res
