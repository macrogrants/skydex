import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Catalogue-level planted test (RULES frozen design): uniform-shuffle base +
injected disc excess {0.2,0.4,0.8}xNmed(real) at 5 eligible centres per field
per level, 1 worker. usage: 04_planted.py"""
import sys, json
sys.path.insert(0,"code/muse_superclusters")
import numpy as np, pandas as pd
from sclib import load_field, analyse_points, draw_uniform, R_ARCMIN, THR, SUFFIX
rng=np.random.default_rng(20261212)
rows=[]
for prog in ["1049","1062","1084"]:
    F=load_field(prog); G=F["G"]
    summ=json.load(open(f"work/muse_superclusters/census_{prog}{SUFFIX}.json"))
    Nmed_real=float(summ["full"]["Nmed"])
    eidx=np.where(F["eligible"])[0]
    centres=rng.choice(eidx,size=5,replace=False)
    for frac in (0.2,0.4,0.8):
        for ci in centres:
            base=draw_uniform(F,len(G),rng,stratified=False)
            nextra=int(round(frac*Nmed_real))
            rr=R_ARCMIN*np.sqrt(rng.uniform(0,1,size=nextra)); th=rng.uniform(0,2*np.pi,size=nextra)
            inj=np.column_stack([F["C"][ci,0]+rr*np.cos(th),F["C"][ci,1]+rr*np.sin(th)])
            pts=np.vstack([base,inj])
            a=analyse_points(F,pts)
            iy=int(round(F["C"][ci,1]-F["ymin"])); ix=int(round(F["C"][ci,0]-F["xmin"]))
            ratio=float(a["N"][iy,ix]/a["Nmed"])
            reg_id=int(a["lab"][iy,ix]); reg_cells=int((a["lab"]==reg_id).sum()) if reg_id>0 else 0
            rec=bool(a["super"][iy,ix] and reg_cells>=5)
            rows.append(dict(prog=prog,frac=frac,centre_ra=float(F["inv"](F["C"][ci,0],F["C"][ci,1])[0]),
                centre_dec=float(F["inv"](F["C"][ci,0],F["C"][ci,1])[1]),nextra=nextra,
                centre_ratio=ratio,recovered=rec,reg_cells=reg_cells,Nmed_planted=float(a["Nmed"])))
            print(prog,frac,ci,round(ratio,3),rec,reg_cells,flush=True)
df=pd.DataFrame(rows); df.to_csv(f"work/muse_superclusters/planted{SUFFIX}.csv",index=False)
summ=df.groupby(["prog","frac"])["recovered"].mean().reset_index().rename(columns={"recovered":"recovery_frac"})
summ.to_csv(f"work/muse_superclusters/planted_summary{SUFFIX}.csv",index=False)
print(summ.to_string(index=False))
