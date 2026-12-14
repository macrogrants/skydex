import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Skydex index cone (10as) + 2as dedupe vs pm Kepler candidates, keppmroman
# passers, keporphanx UNKNOWN rows, 1007pmroman passers if present (read-only).
import subprocess, numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_1007orphan"
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
F[["rid","ra","dec"]].to_csv(f"{OUT}/skydex_in.csv",index=False)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",f"{OUT}/skydex_in.csv","--id-col","rid","--radius","10","--out",f"{OUT}/skydex_matches.csv"],capture_output=True,text=True)
open(f"{OUT}/skydex_stdout.txt","w").write((r.stdout or "")+(r.stderr or ""))
print("rc",r.returncode); print((r.stdout or "")[-1500:])
def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def nn2(qra,qdec,cra,cdec):
    t=cKDTree(unit(cra,cdec)); d,i=t.query(unit(qra,qdec),workers=1)
    return 2*np.arcsin(np.clip(d/2,0,1))*206264.80624709636,i
lists={}
specs=[("pm_kepler","work/pm/kepler1087/products/kepler_candidates.csv"),
       ("keppmroman_passers","work/muse_keppmroman/passers_gaia.csv"),
       ("keporphanx_unknown","work/muse_keporphanx/unknown_objects.csv"),
       ("pm1007_passers","work/muse_1007pmroman/passers_gaia.csv")]
for name,path in specs:
    try:
        d=pd.read_csv(path)
        rac=[c for c in d.columns if c.lower().startswith("ra") or c.lower() in ("rra",)][0]
        decc=[c for c in d.columns if c.lower().startswith("dec") or c.lower() in ("rdec",)][0]
        if name=="pm_kepler": rac,decc="rra","rdec"
        lists[name]=d[[rac,decc]].apply(pd.to_numeric,errors="coerce").dropna().values
        print(name,len(d),rac,decc,flush=True)
    except Exception as e: print(name,"unavailable",repr(e)[:160],flush=True)
rows=[]
for _,r in F.iterrows():
    row=dict(rid=int(r.rid))
    for name,arr in lists.items():
        if len(arr)==0: row[name+"_d"]=np.nan; continue
        dd,ii=nn2([r.ra],[r.dec],arr[:,0],arr[:,1]); row[name+"_d"]=float(dd[0])
    rows.append(row)
pd.DataFrame(rows).to_csv(f"{OUT}/dedupe.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False))
