import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_lag2mapskep/"
T=pd.read_csv(ROOT+"/work/muse_keppersistence/targets.csv",dtype={"prog":str})
Q=pd.read_csv(ROOT+"/work/muse_keppersistence/quads.csv",dtype={"prog":str})
# frozen: identical sample to muse_keppersistencemap (contam1==False only);
# per lag, succ_exp is succ2_exp (lag2) or succ3_exp (lag3) from the design table.
T=T[~T.contam1.astype(bool)].copy()
sat=T["sat"].astype(bool)
prim=T[sat&(T.ab>=15)&(T.ab<17)].copy(); prim["sample"]="primary"
bright=T[sat&(T.ab<15)].copy(); bright["sample"]="bright"
rng=np.random.default_rng(20261214)
null=T[(~sat)&(T.ab>=19)&(T.ab<21)].copy()
keep=[]
for det,g in null.groupby("det"):
    keep.append(g.iloc[rng.permutation(len(g))[:30]])
null=pd.concat(keep) if keep else null.iloc[0:0]
null["sample"]="nullpop"
qmap={str(r.quad_id):r for r in Q.itertuples()}
for lag,succ_col,dt_col in ((2,"succ2_exp","dt2_min"),(3,"succ3_exp","dt3_min")):
    rows=[]
    for df in (prim,bright,null):
        for r in df.itertuples():
            q=qmap[str(r.quad_id)]
            rows.append(dict(prog="1087",filt="f146",det=int(r.det),x=float(r.x),y=float(r.y),
                kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.sample),
                pred_exp=str(q.pred_exp),succ_exp=str(getattr(r,succ_col)),lag=lag,
                dt_min=float(getattr(q,dt_col)),pair_id=str(r.quad_id),
                contam_mid1=bool(r.contam_mid1),contam_mid2=bool(r.contam_mid2)))
    A=pd.DataFrame(rows)
    A.to_csv(OUT+"targets_lag%d.csv"%lag,index=False)
    print("lag",lag,"prim",len(prim),"bright",len(bright),"nullpop(capped)",len(null),"total",len(A))
    print(A.groupby("sample").size().to_string())
    print("unique succ det-images",A.drop_duplicates(["succ_exp","det"]).shape[0],"pairs (quads)",A.pair_id.nunique())
    print("dt_min range %.2f-%.2f"%(A.dt_min.min(),A.dt_min.max()))
    print("primary contam_mid1",int(((A["sample"]=="primary")&A.contam_mid1.astype(bool)).sum()),
          "contam_mid2",int(((A["sample"]=="primary")&A.contam_mid2.astype(bool)).sum()))
    print(A[A["sample"]=="primary"].groupby("det").size().to_string())
