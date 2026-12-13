"""Barredgalaxies parent sample + ellipticity/size ranking (RULES.md frozen 2026-12-12, before ranking).
Reads muse_mergers consolidated parents read-only. Top20/field greedy >=3arcsec + 10 controls/field seed 20261212.
Trail masking (Amendment A1): semimajor<=2.5, ellipticity<=0.60 frozen caps; segment-area cut dropped pre-pixel.
usage: 01_build.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_barredgalaxies",exist_ok=True)
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*np.cos(np.radians(dec1)),np.asarray(dec1,float)-np.asarray(dec2,float))
def load_pos(path, cols=("ra","dec")):
    try:
        d=pd.read_csv(path); return d
    except Exception: return None
merg_clear=load_pos("work/muse_mergers/clear.csv")
dust=load_pos("work/muse_dustlane/targets.csv")
barf=load_pos("work/muse_barfrac/targets.csv")
def mindist(df, ref):
    if ref is None or len(ref)==0: return np.full(len(df),1e9)
    out=np.full(len(df),1e9)
    for r in ref.itertuples():
        out=np.minimum(out, sep(df.ra.values,df.dec.values,r.ra,r.dec))
    return out
summ=[]
for prog in ["1049","1062","1084"]:
    G=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet")
    print(prog,"mergers parent n",len(G),flush=True)
    parent=G[(G.m158>=18.5)&(G.m158<=23.0)&(G.sn08>=20)&(G.extf>0.5)&(G.ellipticity>=0.30)&(G.ellipticity<=0.60)&
             (G.semimajor>=0.60)&(G.semimajor<=2.5)&(G.r50>=0.35)&(G.nn_distance>=2.5)&(G.psf_flags==0)&
             (G.nrows>=3)&(G.nvis>=2)].copy()
    print(prog,"barredgalaxies parent",len(parent),flush=True)
    def pct(x): return pd.Series(np.asarray(x,float)).rank(pct=True,method="average").values
    parent["p_ell"]=pct(parent.ellipticity.values)
    parent["p_semi"]=pct(np.log10(np.clip(parent.semimajor.values,1e-3,None)))
    parent["p_mag"]=pct(-parent.m158.values)
    parent["score"]=0.40*parent.p_ell+0.35*parent.p_semi+0.25*parent.p_mag
    parent=parent.sort_values(["score","ra","dec"],ascending=[False,True,True]).reset_index(drop=True)
    parent["rank"]=np.arange(1,len(parent)+1); parent["prog"]=prog
    idx=[]; sra=[]; sdec=[]
    for i in range(len(parent)):
        r=parent.iloc[i]
        if all(sep(r.ra,r.dec,a,b)>3.0 for a,b in zip(sra,sdec)):
            idx.append(i); sra.append(r.ra); sdec.append(r.dec)
        if len(idx)>=20: break
    top=parent.iloc[idx].copy()
    rng=np.random.default_rng(20261212); cand=parent.drop(index=top.index).copy()
    mask=np.ones(len(cand),bool)
    for a,b in zip(sra,sdec): mask &= sep(cand.ra.values,cand.dec.values,a,b)>3.0
    cand=cand[mask]; draw=rng.choice(len(cand),size=min(10,len(cand)),replace=False); controls=cand.iloc[sorted(draw)].copy()
    for df in (top,controls):
        df["mergers_overlap_arcsec"]=mindist(df,merg_clear); df["is_mergers_overlap"]=df["mergers_overlap_arcsec"]<=10.0
        df["dustlane_overlap_arcsec"]=mindist(df,dust); df["is_dustlane_overlap"]=df["dustlane_overlap_arcsec"]<=10.0
        df["barfrac_overlap_arcsec"]=mindist(df,barf); df["is_barfrac_overlap"]=df["barfrac_overlap_arcsec"]<=10.0
    parent.to_parquet(f"work/muse_barredgalaxies/parent_{prog}.parquet",index=False)
    top.to_csv(f"work/muse_barredgalaxies/top20_{prog}.csv",index=False); controls.to_csv(f"work/muse_barredgalaxies/controls_{prog}.csv",index=False)
    summ.append(dict(prog=prog,mergers_parent=int(len(G)),barredgalaxies_parent=int(len(parent)),n_top=int(len(top)),n_controls=int(len(controls)),
                     top_ranks=top["rank"].astype(int).tolist(),
                     top_mergers_overlap=int(top.is_mergers_overlap.sum()),ctl_mergers_overlap=int(controls.is_mergers_overlap.sum()),
                     top_dustlane_overlap=int(top.is_dustlane_overlap.sum()),ctl_dustlane_overlap=int(controls.is_dustlane_overlap.sum()),
                     top_barfrac_overlap=int(top.is_barfrac_overlap.sum()),ctl_barfrac_overlap=int(controls.is_barfrac_overlap.sum())))
    print(top[["ra","dec","m158","score","ellipticity","semimajor","r50","sn08","nn_distance","is_mergers_overlap","is_dustlane_overlap","is_barfrac_overlap"]].to_string(index=False),flush=True)
open("work/muse_barredgalaxies/build_summary.json","w").write(json.dumps(summ,indent=1)); print(json.dumps(summ,indent=1))
