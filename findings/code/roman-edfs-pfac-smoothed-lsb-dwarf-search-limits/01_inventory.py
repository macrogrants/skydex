import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, key_for
info={}
for line in open("data/index/keys.tsv"):
    if "/L3/" not in line or "_coadd.asdf" not in line: continue
    k,mod,sz=line.rstrip("\n").split("\t"); info[k.split("/")[-1]]=(mod,int(sz))
rows=[]
for prog,B in BLOCKS.items():
    for cell in B["cells"]:
        for tag,visit,filt in (("primary",B["visit"],B["filt"]),("second",B["second_visit"],B["second_filt"])):
            key=key_for(prog,visit,cell,filt); base=key.split("/")[-1]
            rows.append(dict(prog=prog,cell=cell,tag=tag,visit=visit,filt=filt,key=key,present=base in info,modified=info.get(base,(None,None))[0],size=info.get(base,(None,None))[1]))
df=pd.DataFrame(rows); os.makedirs("work/muse_smoothdwarfs/results",exist_ok=True)
df.to_csv("work/muse_smoothdwarfs/results/inventory.csv",index=False)
print(df.groupby(["prog","tag"])["present"].agg(["sum","count"]).to_string())
print("total GB primary", df[df.tag=="primary"]["size"].sum()/1e9)
