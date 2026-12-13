"""Stratified sample per RULES.md (frozen 2026-12-13). Reads PR741 parents read-only.
usage: 01_sample.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
PROGS=["1049","1062","1084"]; EXPECT={"1049":64073,"1062":90041,"1084":217586}
BINS=[(18,20),(20,21),(21,22),(22,23)]; SEED=20261215; PER=12
rows=[]; elig={}
COLS=["gx","gy","ra","dec","nrows","nvis","m158","flux158","semimajor","semiminor","ellipticity","segment_area","nn_distance","r50","growth","rep_cell","rep_x","rep_y","rep_visit","rank"]
for prog in PROGS:
    par=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet", columns=COLS)
    assert len(par)==EXPECT[prog], (prog,len(par))
    e=par[(par.m158>=18)&(par.m158<=23)&(par.semimajor>=0.20)&(par.r50>=0.20)&(par.nn_distance>=3.0)].copy()
    elig[prog]={"parent":int(len(par)),"eligible":int(len(e))}
    print(prog,"parent",len(par),"eligible",len(e),flush=True)
    for lo,hi in BINS:
        sub=e[(e.m158>=lo)&(e.m158<hi) if hi<=22 else (e.m158>=lo)&(e.m158<=hi)]
        # last bin inclusive of 23.0 to match <=23 cut; bins are [18,20),[20,21),[21,22),[22,23]
        elig[prog][f"{lo}-{hi}"]=int(len(sub))
        rng=np.random.default_rng(SEED+int(prog)*100+lo)
        idx=rng.choice(len(sub), size=PER, replace=False)
        drawn=sub.iloc[sorted(idx)]
        for _,r in drawn.iterrows():
            rows.append(dict(prog=prog,magbin=f"{lo}-{hi}",ra=float(r.ra),dec=float(r.dec),m158=float(r.m158),
                flux158=float(r.flux158),semimajor=float(r.semimajor),semiminor=float(r.semiminor),
                ellipticity=float(r.ellipticity),segment_area=float(r.segment_area),nn_distance=float(r.nn_distance),
                r50=float(r.r50),growth=float(r.growth),nrows=int(r.nrows),nvis_cat=int(r.nvis),rank_parent=int(r["rank"]),
                rep_cell=(r.rep_cell if isinstance(r.rep_cell,str) else ""),rep_x=(float(r.rep_x) if pd.notna(r.rep_x) else np.nan),
                rep_y=(float(r.rep_y) if pd.notna(r.rep_y) else np.nan),rep_visit=(str(r.rep_visit) if isinstance(r.rep_visit,str) else "")))
S=pd.DataFrame(rows)
assert len(S)==144, len(S)
# codes per field in draw order
S["code"]=[f"GA-{r.prog}-{i+1:02d}" for i,r in enumerate(S.itertuples())]
# fix: codes above enumerate globally per prog via group counter
counters={}; codes=[]
for r in S.itertuples():
    counters[r.prog]=counters.get(r.prog,0)+1; codes.append(f"GA-{r.prog}-{counters[r.prog]:02d}")
S["code"]=codes
os.makedirs("work/muse_galasym/stamps",exist_ok=True)
S.to_csv("work/muse_galasym/sample.csv",index=False)
json.dump(elig,open("work/muse_galasym/eligible_counts.json","w"),indent=1)
print(S.groupby(["prog","magbin"]).size().to_string())
print(json.dumps(elig,indent=1))
