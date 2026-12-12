import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import requests
UA={"User-Agent":"python-requests muse_gc"}
def tap(q):
    r=requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=UA,timeout=60)
    return r.text.strip()
out=[]
ctl=tap("SELECT TOP 5 main_id,ra,dec,otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',55.506354,-47.222014,0.0167))=1")
print("CONTROL NGC1433 cone:\n",ctl); out.append("CONTROL\n"+ctl)
for name,ra,dec,deg in [("NGC1433",55.506354,-47.222014,0.221),("NGC3213",155.322197,19.651721,0.091),("NGC7145",328.334196,-47.882563,0.085),("PGC028923",150.043203,2.155949,0.072)]:
    t=tap(f"SELECT TOP 20 main_id,ra,dec,otype FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{deg}))=1")
    print(name,"\n",t); out.append(name+"\n"+t)
out.append("otype='GCl' TAP query: ERROR Unknown object type GCl (tried also GClC/GC) - catalogued-GC otype check NOT CHECKED via TAP otype filter; all-types cones above are the check performed.")
open("work/muse_gc/results/simbad_gcl_cones.txt","w").write("\n".join(out)+"\n")
