import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"
Md=pd.read_csv(W+"median_table.csv")
Md1=pd.read_csv(ROOT+"/work/muse_1061persistencemap/median_table.csv")  # PR1575 lag-1, read-only
rows=[]
for r in Md.itertuples():
    q=Md1[(Md1.level==r.level)&(Md1.group==r.group)&(Md1["sample"]==r.sample)]
    if len(q):
        q=q.iloc[0]
        rows.append(dict(kind="template_median_ratio",lag=int(r.lag),level=r.level,group=r.group,sample=r.sample,
            lag_median_stack_A02_raw=float(r.median_stack_A02_raw),lag1_median_stack_A02_raw=float(q.median_stack_A02_raw),
            ratio=float(r.median_stack_A02_raw/q.median_stack_A02_raw) if q.median_stack_A02_raw else np.nan,
            n_centre=int(r.n_centre)))
# paired per-target diagnostic vs PR1575 lag-1 aperture scalars (read-only; row = tid there)
sc1=np.load(ROOT+"/work/muse_1061persistencemap/aperture_scalars.npz"); A1=sc1["A02"]; V1=sc1["valid"]
sc=np.load(W+"aperture_scalars.npz"); A=sc["A02"]; V=sc["valid"]; tids=sc["tids"]
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True)
assert np.array_equal(T["tid"].to_numpy(),tids)
def paired(arr,valid,i):
    if not valid[i,0]: return np.nan
    cc=[arr[i,s] for s in (1,2) if valid[i,s]]
    return float(arr[i,0]-np.mean(cc)) if cc else np.nan
for lag in (2,3):
    idx=np.where(T.lag.to_numpy()==lag)[0]
    for filt in ["all"]+sorted(T[T.lag==lag].filt.unique()):
        sel=[i for i in idx if (filt=="all" or str(T.filt.iloc[i])==filt) and str(T["sample"].iloc[i])=="primary"]
        p1=[]; pL=[]
        for i in sel:
            a=paired(A1,V1,int(T.tid.iloc[i])); b=paired(A,V,i)
            if np.isfinite(a) and np.isfinite(b): p1.append(a); pL.append(b)
        p1=np.array(p1); pL=np.array(pL)
        m=p1>30
        rows.append(dict(kind="paired_primary",lag=int(lag),level="filt_pooled" if filt!="all" else "overall",group=filt,sample="primary",
            lag_median_stack_A02_raw=float(np.median(pL)) if len(pL) else np.nan,
            lag1_median_stack_A02_raw=float(np.median(p1)) if len(p1) else np.nan,
            ratio=float(np.median(pL)/np.median(p1)) if len(p1) and np.median(p1) else np.nan,
            paired_median_ratio_F1gt30=float(np.median(pL[m]/p1[m])) if m.sum() else np.nan,
            n_paired=int(len(p1)),n_F1gt30=int(m.sum())))
D=pd.DataFrame(rows); D.to_csv(W+"decay_table.csv",index=False)
print(D[D.level.isin(["overall","filt_pooled"])].to_string())
