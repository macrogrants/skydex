import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_keppersistencemap/"
T=pd.read_csv(ROOT+"/work/muse_keppersistence/targets.csv",dtype={"prog":str})
Q=pd.read_csv(ROOT+"/work/muse_keppersistence/quads.csv",dtype={"prog":str})
# frozen: contam1==False only; quads define pred->succ1 pairs (read-only design inputs)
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
predmap=dict(zip(Q.quad_id.astype(str),Q.pred_exp.astype(str)))
rows=[]
for df in (prim,bright,null):
    for r in df.itertuples():
        rows.append(dict(prog="1087",filt="f146",det=int(r.det),x=float(r.x),y=float(r.y),
            kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.sample),
            pred_exp=predmap[str(r.quad_id)],succ_exp=str(r.succ1_exp),pair_id=str(r.quad_id)))
A=pd.DataFrame(rows)
A.to_csv(OUT+"targets_all.csv",index=False)
print("prim",len(prim),"bright",len(bright),"nullpop(capped)",len(null))
print(A.groupby("sample").size().to_string())
print("unique succ det-images",A.drop_duplicates(["succ_exp","det"]).shape[0])
print("pairs (quads)",A.pair_id.nunique())
print(A[A["sample"]=="primary"].groupby("det").size().to_string())
print("primary AB<16 / 16-17:",int(((A["sample"]=="primary")&(A.ab<16)).sum()),int(((A["sample"]=="primary")&(A.ab>=16)).sum()))
