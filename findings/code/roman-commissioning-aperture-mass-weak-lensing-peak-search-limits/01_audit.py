import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import pyarrow.parquet as pq
rows=[]
# exposure index counts (1049 fetch scope)
idx=pd.read_csv("data/index/exposures_1049.csv",dtype=str)
sel=idx[(idx.filt=="F158")&(idx.quality=="OK")].sort_values("exp")
sel.to_csv("work/muse_weakpeak/results/exposure_selection_1049.csv",index=False)
rows.append(dict(item="1049_F158_OK_exposures",value=len(sel)))
# novelty index version (read-only)
try:
    ver=open("work/skydex_index/VERSION.txt").read().replace("\n"," | ")
except Exception as e:
    ver=f"unreadable {e}"
rows.append(dict(item="skydex_index_version",value=ver[:300]))
# shear2pt source products reused for 1062/1084: schema + counts only (no peak stat)
for prog in ["1062","1084"]:
    f=pq.ParquetFile(f"work/muse_shear2pt/results/sources_{prog}.parquet")
    rows.append(dict(item=f"{prog}_shear2pt_sources_rows",value=f.metadata.num_rows))
    rows.append(dict(item=f"{prog}_shear2pt_sources_cols",value=",".join(f.schema_arrow.names)))
sc=pd.read_csv("work/muse_shear2pt/results/source_counts.csv")
rows.append(dict(item="shear2pt_primary_counts",value=sc.to_csv(index=False).replace("\n"," | ")))
au=pd.read_csv("work/muse_shear2pt/results/audit_reuse.csv")
au.to_csv("work/muse_weakpeak/results/audit_reuse.csv",index=False)
rows.append(dict(item="audit_reuse_rows",value=len(au)))
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    rows.append(dict(item=f"{prog}_sample2_rows",value=len(d)))
    rows.append(dict(item=f"{prog}_sample2_ra_range",value=f"{d.ra.min():.4f} {d.ra.max():.4f}"))
    rows.append(dict(item=f"{prog}_sample2_dec_range",value=f"{d.dec.min():.4f} {d.dec.max():.4f}"))
cl=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
cl[cl.prog.astype(str).isin(["1049","1062","1084"])].to_csv("work/muse_weakpeak/results/known_clusters.csv",index=False)
rows.append(dict(item="known_clusters_in_scope",value=len(cl[cl.prog.astype(str).isin(["1049","1062","1084"])])))
pd.DataFrame(rows).to_csv("work/muse_weakpeak/results/audit.csv",index=False)
print(pd.DataFrame(rows).to_string())
