import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import sys
import numpy as np, pandas as pd

def peek(path):
    print("\n===",path, os.path.exists(path))
    if not os.path.exists(path): return None
    try:
        df=pd.read_parquet(path)
    except Exception as e:
        print("read fail",e); return None
    print("shape",df.shape)
    print(df.dtypes.to_string())
    print(df.head(3).to_string())
    return df

for p in ["work/pm/cosmos/roman_det.parquet","work/pm/cosmos/exposures.csv",
          "work/ucd/edfs1062/det.parquet","work/ucd/edfs1062/exposures.csv",
          "work/ucd/p1084_p00/det.parquet","work/ucd/p1084_p00/exposures.csv"]:
    if p.endswith(".csv"):
        print("\n===",p, os.path.exists(p))
        if os.path.exists(p):
            df=pd.read_csv(p); print(df.shape); print(df.dtypes.to_string()); print(df.head(5).to_string())
    else:
        peek(p)
