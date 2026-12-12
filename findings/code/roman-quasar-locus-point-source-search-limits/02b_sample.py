import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pandas as pd
BASE="the project root"; OUT=f"{BASE}/work/muse_qsolocus/results"
parts=[]
for prog in ["1062","1084","1049"]:
    P=pd.read_csv(f"{OUT}/passers_{prog}.csv",dtype={"prog":str})
    P=P[P["magtier"].isin(["A","B"])].copy(); parts.append(P)
    print(prog,"tierAB passers",len(P),flush=True)
A=pd.concat(parts,ignore_index=True)
A=A[A.m_f158>=20.0].sort_values("m_f158").head(120).reset_index(drop=True)
A.to_csv(f"{BASE}/work/muse_qsolocus/pixel_sample.csv",index=False)
print(A.groupby(["prog","tier","magtier"]).size().to_string())
print("m158 range",A.m_f158.min(),A.m_f158.max())
