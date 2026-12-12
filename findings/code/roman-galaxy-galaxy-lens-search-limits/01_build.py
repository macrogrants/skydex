import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
os.makedirs("work/muse_lensedgal",exist_ok=True)
def ab(f): return 31.4-2.5*np.log10(np.where(np.asarray(f)>0,f,np.nan))
def load(prog):
    if prog=="1049": fs=sorted(glob.glob("work/muse_lensedqso/master1049_*.parquet"))
    else: fs=sorted(glob.glob(f"work/highz/master/{prog}_*.parquet"))
    d=pd.concat([pd.read_parquet(f) for f in fs],ignore_index=True)
    print(prog,"raw master rows",len(d),flush=True); return d
def colour(d,prog):
    f158=d.f2_f158.to_numpy(float); e158=d.e2_f158.to_numpy(float); sn158=f158/e158
    def col(filt):
        fb=d[f"f2_{filt}"].to_numpy(float); eb=d[f"e2_{filt}"].to_numpy(float)
        sn=fb/eb; C=ab(fb)-ab(f158)
        eC=np.sqrt((eb/np.where(fb!=0,fb,np.nan))**2+(e158/np.where(f158!=0,f158,np.nan))**2)*2.5/np.log(10)
        return C,eC,sn,fb,eb
    if prog in ("1062","1049"):
        C,eC,snB,fb,eb=col("f062")
        return np.array(["f062"]*len(d),object),C,eC,snB,sn158,fb,eb
    else:
        C6,e6,s6,fb6,eb6=col("f106"); C2,e2,s2,fb2,eb2=col("f129")
        use129=~((s6>=5)&np.isfinite(C6))
        C=np.where(use129,C2,C6); eC=np.where(use129,e2,e6); snB=np.where(use129,s2,s6)
        fb=np.where(use129,fb2,fb6); eb=np.where(use129,eb2,eb6)
        B=np.where(use129,"f129","f106")
        return B,C,eC,snB,sn158,fb,eb
def dedup(d):
    key=d.snmax_f158.fillna(0).to_numpy(float) if "snmax_f158" in d else np.zeros(len(d))
    ra=np.radians(d.ra.to_numpy(float)); dec=np.radians(d.dec.to_numpy(float))
    U=np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
    tree=cKDTree(U); r=2*np.sin(np.radians(0.5/3600)/2)
    pairs=tree.query_pairs(r,output_type="ndarray")
    parent=np.arange(len(d))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    if len(pairs):
        for a,b in pairs:
            ra_,rb=find(a),find(b)
            if ra_!=rb: parent[rb]=ra_
    root=np.array([find(i) for i in range(len(d))])
    best={}
    for i in range(len(d)):
        rt=root[i]
        if rt not in best or key[i]>key[best[rt]]: best[rt]=i
    keep=np.array(sorted(best.values())); print("dedup 0.5arcsec:",len(d),"->",len(keep),flush=True)
    return d.iloc[keep].reset_index(drop=True)
def getcol(d,name,default=np.nan):
    return d[name].to_numpy(float) if name in d else np.full(len(d),default)

summary=[]
for prog in ["1062","1084","1049"]:
    d=load(prog); d=dedup(d)
    B,C,eC,snB,sn158,fb,eb=colour(d,prog)
    d["B"]=B; d["C"]=C; d["eC"]=eC; d["snB"]=snB; d["sn158f2"]=sn158
    d["mag158_f4"]=ab(d.f4_f158.to_numpy(float)); d["mag158_f2"]=ab(d.f2_f158.to_numpy(float)); d["magB_f2"]=ab(fb)
    rB=np.where(B=="f062",getcol(d,"r50_f062"),np.where(B=="f106",getcol(d,"r50_f106"),getcol(d,"r50_f129")))
    d["r50_B"]=rB
    ndetB=np.where(B=="f062",getcol(d,"ndet_f062"),np.where(B=="f106",getcol(d,"ndet_f106"),getcol(d,"ndet_f129")))
    ncovB=np.where(B=="f062",getcol(d,"ncov_f062"),np.where(B=="f106",getcol(d,"ncov_f106"),getcol(d,"ncov_f129")))
    d["ndet_B"]=ndetB; d["ncov_B"]=ncovB
    redcut=np.where(B=="f062",1.5,np.where(B=="f106",0.8,0.4))
    lens=(d.mag158_f4.between(17,21)&(d.sn158f2>=20)&(d.snB>=5)&(d.C>=pd.Series(redcut,index=d.index))&(d.r50_f158>=0.22)).to_numpy()
    blueoff=np.where(B=="f062",0.8,np.where(B=="f106",0.5,0.4))
    bluegal=(d.mag158_f4.between(17,21)&(d.sn158f2>=20)&(d.snB>=5)&(d.C<=pd.Series(redcut-blueoff,index=d.index))&(d.r50_f158>=0.22)).to_numpy()
    abscut=np.where(B=="f062",1.00,np.where(B=="f106",0.45,0.30))
    feat=(sn158>=8)&(snB>=5)&d.mag158_f2.between(19,26).to_numpy()&(d.C.to_numpy()<=abscut)&(~lens)
    cols=["prog","cell","ra","dec","x","y","B","C","eC","snB","sn158f2","mag158_f4","mag158_f2","magB_f2","r50_f158","r50_B","ndet_f158","ncov_f158","ndet_B","ncov_B","f2_f158"]
    # ncov_f158 may be suffixed in master; handle
    if "ncov_f158" not in d and "ncov_f158.1" in d: d["ncov_f158"]=d["ncov_f158.1"]
    if "ndet_f158" not in d and "ndet_f158.1" in d: d["ndet_f158"]=d["ndet_f158.1"]
    d["prog"]=prog
    for name,mask in [("lens",lens),("bluegal",bluegal),("features",feat)]:
        sub=d[mask].copy()
        sub.to_csv(f"work/muse_lensedgal/{name}_{prog}.csv",index=False,columns=cols)
        print(prog,name,int(mask.sum()),flush=True)
    summary.append(dict(prog=prog,n_catalogue=len(d),n_lens=int(lens.sum()),n_bluegal=int(bluegal.sum()),n_features=int(feat.sum())))
pd.DataFrame(summary).to_csv("work/muse_lensedgal/sample_counts.csv",index=False)
print(pd.DataFrame(summary).to_string(index=False))
