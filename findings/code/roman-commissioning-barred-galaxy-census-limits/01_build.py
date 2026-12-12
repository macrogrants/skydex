"""Barfrac parent sample + detectability ranking (RULES.md frozen 2026-12-12, before ranking).
Reads muse_mergers consolidated parents read-only. Top30/field greedy >=3arcsec + 10 controls/field seed 20261212.
No PA/colour in parent schema (verified pre-freeze), so ranking is a detectability proxy only.
usage: 01_build.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_barfrac",exist_ok=True)
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*np.cos(np.radians(dec1)),np.asarray(dec1,float)-np.asarray(dec2,float))
clear=pd.read_csv("work/muse_mergers/clear.csv") if os.path.exists("work/muse_mergers/clear.csv") else None
summ=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet")
    print(prog,"mergers parent n",len(G),"cols",list(G.columns),flush=True)
    parent=G[(G.m158>=18.5)&(G.m158<=23.0)&(G.sn08>=25)&(G.extf>0.5)&(G.semimajor>=0.8)&(G.semimajor<=3.0)&(G.r50>=0.4)&(G.ellipticity>=0.05)&(G.ellipticity<=0.55)&(G.nn_distance>=3.0)&(G.psf_flags==0)&(G.nrows>=3)&(G.nvis>=2)].copy()
    print(prog,"barfrac parent",len(parent),flush=True)
    def pct(x): return pd.Series(np.asarray(x,float)).rank(pct=True,method="average").values
    parent["p_semi"]=pct(np.log10(parent.semimajor.values)); parent["p_mag"]=pct(-parent.m158.values); parent["p_sn"]=pct(np.log10(np.clip(parent.sn08.values,1e-3,None)))
    parent["score"]=0.4*parent.p_semi+0.3*parent.p_mag+0.3*parent.p_sn
    parent=parent.sort_values(["score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True); parent["rank"]=np.arange(1,len(parent)+1); parent["prog"]=prog
    idx=[]; sra=[]; sdec=[]
    for i in range(len(parent)):
        r=parent.iloc[i]
        if all(sep(r.ra,r.dec,a,b)>3.0 for a,b in zip(sra,sdec)): idx.append(i); sra.append(r.ra); sdec.append(r.dec)
        if len(idx)>=30: break
    top=parent.iloc[idx].copy()
    rng=np.random.default_rng(20261212); cand=parent.drop(index=top.index).copy()
    mask=np.ones(len(cand),bool)
    for a,b in zip(sra,sdec): mask &= sep(cand.ra.values,cand.dec.values,a,b)>3.0
    cand=cand[mask]; draw=rng.choice(len(cand),size=min(10,len(cand)),replace=False); controls=cand.iloc[sorted(draw)].copy()
    for df in (top,controls):
        dmin=np.full(len(df),1e9)
        if clear is not None:
            for r in clear.itertuples(): dmin=np.minimum(dmin,sep(df.ra.values,df.dec.values,r.ra,r.dec))
        df["mergers_overlap_arcsec"]=dmin; df["is_mergers_overlap"]=dmin<=10.0
    parent.to_parquet(f"work/muse_barfrac/parent_{prog}.parquet",index=False)
    top.to_csv(f"work/muse_barfrac/top30_{prog}.csv",index=False); controls.to_csv(f"work/muse_barfrac/controls_{prog}.csv",index=False)
    summ.append(dict(prog=prog,mergers_parent=int(len(G)),barfrac_parent=int(len(parent)),n_top=int(len(top)),n_controls=int(len(controls)),top_ranks=top["rank"].astype(int).tolist(),top_overlap=int(top.is_mergers_overlap.sum()),ctl_overlap=int(controls.is_mergers_overlap.sum())))
    print(top[["ra","dec","m158","score","ellipticity","semimajor","r50","sn08","nn_distance","is_mergers_overlap"]].head(35).to_string(index=False),flush=True)
open("work/muse_barfrac/build_summary.json","w").write(json.dumps(summ,indent=1)); print(json.dumps(summ,indent=1))
