import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_1061persistencemap/"
T=pd.read_csv(ROOT+"/work/muse_1061persistence/targets.csv",dtype={"prog":str})
Q=pd.read_csv(ROOT+"/work/muse_1061persistence/quads.csv",dtype={"prog":str})
# frozen: Sample A only, contam1==False only (see RULES.md)
T=T[(T["sample"]=="A")&(~T.contam1.astype(bool))].copy()
sat=T["sat"].astype(bool)
prim=T[sat&(T.ab>=16)&(T.ab<18)].copy(); prim["newsample"]="primary"
bright=T[sat&(T.ab<16)].copy(); bright["newsample"]="bright"
rng=np.random.default_rng(20261214)
null=T[(~sat)&(T.ab>=19)&(T.ab<21)].copy()
keep=[]
for (filt,det),g in null.groupby(["filt","det"]):
    keep.append(g.iloc[rng.permutation(len(g))[:30]])
null=pd.concat(keep) if keep else null.iloc[0:0]
null["newsample"]="nullpop"
predmap=dict(zip(Q.quad_id.astype(str),Q.pred_exp.astype(str)))
rows=[]
for df in (prim,bright,null):
    for r in df.itertuples():
        rows.append(dict(prog="1061",filt=str(r.filt).lower(),det=int(r.det),x=float(r.x),y=float(r.y),
            kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.newsample),
            pred_exp=predmap[str(r.quad_id)],succ_exp=str(r.succ1_exp),pair_id=str(r.quad_id)))
A=pd.DataFrame(rows)
A.to_csv(OUT+"targets_all.csv",index=False)
print("prim",len(prim),"bright",len(bright),"nullpop(capped)",len(null),"nullpop(uncapped candidates)",int(((~sat)&(T.ab>=19)&(T.ab<21)).sum()))
print(A.groupby("sample").size().to_string())
print("unique succ det-images",A.drop_duplicates(["succ_exp","det"]).shape[0])
print("pairs (quads)",A.pair_id.nunique(), sorted(A.pair_id.unique()))
print("primary per filt:"); print(A[A["sample"]=="primary"].groupby("filt").size().to_string())
print("primary per det:"); print(A[A["sample"]=="primary"].groupby("det").size().to_string())
print("primary per filt-det (min/med/max/count):")
print(A[A["sample"]=="primary"].groupby(["filt","det"]).size().agg(["min","median","max","count"]).to_string())
