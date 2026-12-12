"""Rank dustlane parent sample per field from muse_mergers consolidated parents (read-only).
Frozen rules: work/muse_dustlane/RULES.md (2026-12-12). Top20/field + 10 controls/field, seed 20261212.
usage: 01_build.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_dustlane", exist_ok=True)
def sep(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(dec1)), np.asarray(dec1)-np.asarray(dec2))
clear=pd.read_csv("work/muse_mergers/clear.csv")
summ=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet("work/muse_mergers/parent_%s.parquet"%prog)
    print(prog,"mergers parent cols",list(G.columns), "n",len(G), flush=True)
    parent=G[(G.m158>=18.0)&(G.m158<=23.5)&(G.sn08>=15)&(G.extf>0.5)&(G.ellipticity>=0.60)&
             (G.semimajor>=0.35)&(G.semimajor<=3.0)&(G.r50>=0.20)&(G.nn_distance>=2.0)&(G.psf_flags==0)&
             (G.nrows>=3)&(G.nvis>=2)].copy()
    print(prog,"dustlane parent",len(parent), flush=True)
    def pct(x): return pd.Series(x).rank(pct=True,method="average").values
    parent["p_ell"]=pct(parent.ellipticity.values)
    parent["p_semi"]=pct(np.log10(np.clip(parent.semimajor.values,1e-3,None)))
    parent["p_mag"]=pct(-parent.m158.values)
    parent["score"]=0.5*parent.p_ell+0.3*parent.p_semi+0.2*parent.p_mag
    parent=parent.sort_values(["score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True)
    parent["rank"]=np.arange(1,len(parent)+1)
    parent["prog"]=prog
    idx=[]; sra=[]; sdec=[]
    for i in range(len(parent)):
        r=parent.iloc[i]
        if all(sep(r.ra,r.dec,a,b)>2.0 for a,b in zip(sra,sdec)):
            idx.append(i); sra.append(r.ra); sdec.append(r.dec)
        if len(idx)>=20: break
    top=parent.iloc[idx].copy()
    rng=np.random.default_rng(20261212)
    cand=parent.drop(index=top.index).copy()
    mask=np.ones(len(cand),bool); ra_c=cand.ra.values; dec_c=cand.dec.values
    for a,b in zip(sra,sdec): mask &= sep(ra_c,dec_c,a,b)>2.0
    cand=cand[mask]
    draw=rng.choice(len(cand),size=10,replace=False)
    controls=cand.iloc[sorted(draw)].copy()
    for df in (top,controls):
        dmin=np.full(len(df),1e9)
        for r in clear.itertuples():
            dmin=np.minimum(dmin, sep(df.ra.values,df.dec.values,r.ra,r.dec))
        df["mergers_overlap_arcsec"]=dmin
        df["is_mergers_overlap"]=dmin<=10.0
    parent.to_parquet("work/muse_dustlane/parent_%s.parquet"%prog,index=False)
    top.to_csv("work/muse_dustlane/top20_%s.csv"%prog,index=False)
    controls.to_csv("work/muse_dustlane/controls_%s.csv"%prog,index=False)
    summ.append(dict(prog=prog,mergers_parent=int(len(G)),dustlane_parent=int(len(parent)),
                     top_ranks=top["rank"].astype(int).tolist(),
                     top_overlap=int(top.is_mergers_overlap.sum()),ctl_overlap=int(controls.is_mergers_overlap.sum())))
    print(top[["ra","dec","m158","score","ellipticity","semimajor","nn_distance","is_mergers_overlap"]].to_string(index=False), flush=True)
print(json.dumps(summ,indent=1), flush=True)
open("work/muse_dustlane/build_summary.json","w").write(json.dumps(summ,indent=1))
