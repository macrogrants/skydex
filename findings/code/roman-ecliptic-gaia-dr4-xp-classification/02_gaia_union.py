import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp")
SRC=pathlib.Path("work/muse_gaiadr4ecliptic/gaia")
meta=pd.read_csv("work/muse_gaiadr4ecliptic/roman_sample_meta.csv")
filemap={}
for field in meta.field.astype(str):
    if field.startswith("s1020"): tag=f"dr4_{field}.csv"
    elif field=="1083_303": tag="dr4_1083_303stare.csv"
    elif field=="1083_orion": tag="dr4_1083_orion_irvar.csv"
    else: raise ValueError(field)
    filemap[field]=tag
frames=[]; per={}
for field,tag in filemap.items():
    f=SRC/tag
    d=pd.read_csv(f,dtype={"source_id":str})
    per[field]=int(len(d)); frames.append(d[["source_id"]])
    print(field,tag,len(d),flush=True)
allids=pd.concat(frames,ignore_index=True).drop_duplicates("source_id")
print("union unique gaia ids across 21 subfields:",len(allids),flush=True)
json.dump(dict(per_field=per,union_unique=int(len(allids)),filemap=filemap),open(OUT/"gaia_union_counts.json","w"),indent=1)
print("done (per-field frames are read directly by 03_match; no bulk re-query)")
