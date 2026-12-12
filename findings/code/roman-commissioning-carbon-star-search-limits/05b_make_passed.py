"""Build pixel_passed_carbon.csv = candidates merged with pixel_pass verdicts (on ra/dec/prog/cell)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd
C=pd.read_csv("work/muse_carbonstars/candidates_carbon.csv",dtype={"prog":str})
V=pd.read_csv("work/muse_carbonstars/pixel_verdicts_carbon.csv",dtype={"prog":str})
print("verdicts",len(V),"pass",int(V.pixel_pass.sum()) if len(V) else 0)
if len(V):
    P=V[V.pixel_pass==True].copy()
    M=C.merge(P,on=["prog","cell","ra","dec"],how="inner",suffixes=("","_pix"))
    M.to_csv("work/muse_carbonstars/pixel_passed_carbon.csv",index=False)
    print("pixel_passed rows",len(M)); print(M[["prog","ra","dec"]].to_string() if len(M) else "none")
