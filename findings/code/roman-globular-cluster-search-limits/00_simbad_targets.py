import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import requests, pandas as pd, datetime
UA={"User-Agent":"python-requests muse_gc"}
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    r=requests.get(URL,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=UA,timeout=60)
    r.raise_for_status()
    return r.text.strip()
rows=[]
# must-return control: cone on NGC1433 host-list position
ctl=tap("SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',55.506354,-47.222014,0.05))=1")
print("CONTROL cone NGC1433:\n",ctl)
rows.append(dict(query="control_cone_NGC1433",result=ctl.replace("\n"," | ")))
targets=[("NGC1433","NGC 1433",55.506354,-47.222014),("NGC3213","NGC 3213",155.322197,19.651721),
("NGC7145","NGC 7145",328.334196,-47.882563),("PGC028923","PGC 28923",150.043203,2.155949),
("NGC300","NGC 300",13.723025,-37.684477),("PGC054545","PGC 54545",229.257065,39.695985),
("PGC135733","PGC 135733",149.695044,2.347255),("NGC2822","NGC 2822",138.458331,-69.644819)]
for key,name,ra,dec in targets:
    # cone 60 arcsec (0.0167 deg)
    txt=tap(f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},0.0167))=1")
    print(key,"\n",txt)
    rows.append(dict(query=key,result=txt.replace("\n"," | ")))
pd.DataFrame(rows).to_csv("work/muse_gc/simbad_targets.csv",index=False)
open("work/muse_gc/simbad_targets.txt","w").write("Harvard SIMBAD TAP, "+datetime.datetime.now(datetime.UTC).isoformat()+"\n"+"\n".join(f"{r['query']}: {r['result']}" for r in rows)+"\n")
print("done")
