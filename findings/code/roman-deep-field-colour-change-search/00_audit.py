import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pyarrow.parquet as pq, pandas as pd
base="."
samples=[("1049",base+"/work/pm/cosmos/roman_det.parquet",base+"/work/pm/cosmos/exposures.csv"),("1062",base+"/work/ucd/edfs1062/det.parquet",base+"/work/ucd/edfs1062/exposures.csv"),("1084",base+"/work/ucd/p1084_p00/det.parquet",base+"/work/ucd/p1084_p00/exposures.csv")]
out=[]
for prog,path,exp in samples:
    pf=pq.ParquetFile(path)
    out.append("=== "+prog+" det rows="+str(pf.metadata.num_rows)+" ===")
    out.append("columns: "+", ".join(pf.schema_arrow.names))
    e=pd.read_csv(exp)
    out.append("exposures rows="+str(len(e))+" cols="+",".join(e.columns))
    ct=e.groupby(["epoch","filt"]).size().unstack(fill_value=0)
    out.append("epoch x filt counts:\n"+ct.to_string())
    out.append(e.groupby("epoch")["mjd"].agg(["min","max","count"]).to_string())
    out.append("")
txt="\n".join(out)+"\n"
open(base+"/work/muse_deepcolvar/audit.txt","w").write(txt)
print(txt)
