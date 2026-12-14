import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_m13persistencemap/"
os.makedirs(OUT,exist_ok=True)
T=pd.read_csv(ROOT+"/work/muse_m13persistence/targets.csv",dtype={"prog":str,"succ1_exp":str,"pred_exp":str} if False else {"prog":str})
print("cols pred?", [c for c in T.columns if "exp" in c])
A=T[(T["sample"]=="A")].copy()
print("Sample A rows",len(A))
# predecessor exposure id: derive from pred_id via pairs.csv (read-only)
P=pd.read_csv(ROOT+"/work/muse_m13persistence/pairs.csv",dtype=str)
pmap={str(r.pred_id):str(r.pred_exp) for r in P.itertuples()}
A["pred_exp"]=A["pred_id"].astype(str).map(pmap)
A=A[(A["contam1"]==False)&(A["sep1_arcsec"]>10)].copy()
print("clean sep1>10:",len(A))
prim=A[(A["sat"]==True)&(A["ab"]>=16)&(A["ab"]<18)].copy(); prim["sample2"]="primary"
null=A[(A["sat"]==False)&(A["ab"]>=19)&(A["ab"]<21)].copy(); null["sample2"]="nullpop"
print("prim",len(prim),"nullpop",len(null))
rows=[]
for df in (prim,null):
    for r in df.itertuples():
        rows.append(dict(prog="1055",filt="f146",det=int(r.det),x=float(r.x),y=float(r.y),
            kron=float(r.kron),ab=float(r.ab),sat=bool(r.sat),sample=str(r.sample2),
            pred_exp=str(r.pred_exp),succ_exp=str(r.succ1_exp),pair_id=str(r.pred_id),block=str(r.block)))
O=pd.DataFrame(rows)
assert O.groupby(["sample"]).size().to_dict()=={"nullpop":len(null),"primary":len(prim)}
O.to_csv(OUT+"targets_all.csv",index=False)
print("TOTAL",len(O)); print(O.groupby(["sample"]).size().to_string())
print(O.groupby(["block","sample"]).size().to_string())
print("unique succ det-images",O.drop_duplicates(["succ_exp","det"]).shape[0])
print("prim per det min/max",O[O["sample"]=="primary"].groupby("det").size().min(),O[O["sample"]=="primary"].groupby("det").size().max())
print("prim per block-det min",O[O["sample"]=="primary"].groupby(["block","det"]).size().min())
