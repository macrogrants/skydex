import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_shellgal", exist_ok=True)
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(dec1)), np.asarray(dec1)-np.asarray(dec2))
def pct(x): return pd.Series(x).rank(pct=True,method="average").values
NTOP=20; NCTL=10; SEED=20261213
summ=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet("work/muse_mergers/parent_%s.parquet"%prog)
    parent=G[(G.m158>=18.0)&(G.m158<=22.5)&(G.sn08>=12)&(G.extf>0.5)&(G.psf_flags==0)&(G.nrows>=3)&(G.nvis>=2)&(G.ellipticity<=0.65)&(G.semimajor>=0.50)&(G.semimajor<=4.0)&(G.r50>=0.35)].copy()
    parent["p_growth"]=pct(np.log10(np.clip(parent.growth.values,10**-0.5,10**1.5)))
    parent["p_r50"]=pct(np.log10(np.clip(parent.r50.values,1e-3,None)))
    parent["p_semi"]=pct(np.log10(np.clip(parent.semimajor.values,1e-3,None)))
    parent["p_seg"]=pct(np.log10(np.clip(parent.segment_area.values,1e-3,None)))
    parent["p_ell"]=pct(parent.ellipticity.values)
    parent["score"]=parent.p_growth+parent.p_r50+parent.p_semi+parent.p_seg+parent.p_ell
    parent=parent.sort_values(["score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True)
    parent["rank"]=np.arange(1,len(parent)+1); parent["prog"]=prog
    idx=[]; sra=[]; sdec=[]
    for i in range(len(parent)):
        r=parent.iloc[i]
        if all(sep(r.ra,r.dec,a,b)>2.0 for a,b in zip(sra,sdec)): idx.append(i); sra.append(r.ra); sdec.append(r.dec)
        if len(idx)>=NTOP: break
    top=parent.iloc[idx].copy()
    rng=np.random.default_rng(SEED)
    cand=parent.drop(index=top.index).copy()
    mask=np.ones(len(cand),bool)
    for a,b in zip(sra,sdec): mask &= sep(cand.ra.values,cand.dec.values,a,b)>5.0
    cand=cand[mask]
    draw=rng.choice(len(cand),size=NCTL,replace=False)
    controls=cand.iloc[sorted(draw)].copy()
    parent.to_parquet("work/muse_shellgal/parent_%s.parquet"%prog,index=False)
    top.to_csv("work/muse_shellgal/top20_%s.csv"%prog,index=False)
    controls.to_csv("work/muse_shellgal/controls_%s.csv"%prog,index=False)
    summ.append(dict(prog=prog,mergers_parent=int(len(G)),shell_parent=int(len(parent)),top_ranks=top["rank"].astype(int).tolist(),ctl_ranks=controls["rank"].astype(int).tolist()))
    print(prog,"mergers_parent",len(G),"shell_parent",len(parent),flush=True)
    print(top[["ra","dec","m158","score","ellipticity","semimajor","r50","segment_area","growth","nn_distance"]].to_string(index=False),flush=True)
print(json.dumps(summ,indent=1),flush=True)
open("work/muse_shellgal/build_summary.json","w").write(json.dumps(summ,indent=1))
