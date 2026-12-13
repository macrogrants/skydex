import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import re, pandas as pd
# Independent inventory from keys.tsv (release listing) for 1049/1062/1084:
# distinct (cell,filter) for L3 coadd and L4 sky-cell cat vs cached depth table.
progset={"1049","1062","1084"}
l3={}; l4={}
pat=re.compile(r"_p_v\d+_([0-9]+[mp]\d+x\d+y\d+)_([a-z0-9]+)_(coadd|cat)\.")
# cell ids in keys look like 149p03x26y37 ; pattern above captures it
with open("data/index/keys.tsv") as fh:
    for line in fh:
        parts=line.rstrip("\n").split("\t")
        if len(parts)<1: continue
        key=parts[0]
        # quick prefix filter
        if "/1049/" not in key and "/1062/" not in key and "/1084/" not in key: continue
        m=pat.search(key)
        if not m: continue
        cell,filt,suf=m.group(1),m.group(2).lower(),m.group(3)
        if "/L3/" in key and suf=="coadd": l3.setdefault((key.split("/")[2],filt),set()).add(cell)
        if "/L4/" in key and suf=="cat": l4.setdefault((key.split("/")[2],filt),set()).add(cell)
print("l3 keys",sorted(l3.keys())); print("l4 keys",sorted(l4.keys()))
T=pd.read_csv("work/muse_depthmaps/depth_table.csv",dtype={"prog":str})
rows=[]
allk=sorted(set(l3)|set(l4)|set((str(r.prog),r.filt) for r in T.itertuples()))
for prog,filt in allk:
    s3=l3.get((prog,filt),set()); s4=l4.get((prog,filt),set())
    sc=set(T[(T.prog==prog)&(T.filt==filt)].cell)
    rows.append(dict(prog=prog,filt=filt,n_l3=len(s3),n_l4cell=len(s4),n_cache=len(sc),
        n_l3_only=len(s3-sc),n_cache_only=len(sc-s3),n_l4_only_vs_l3=len(s4-s3),n_l3_only_vs_l4=len(s3-s4),
        cache_only_examples=";".join(sorted(sc-s3)[:5]), l3_only_examples=";".join(sorted(s3-sc)[:5])))
R=pd.DataFrame(rows); R.to_csv("work/muse_depthmaps/inventory_keys.csv",index=False)
print(R.to_string(index=False),flush=True)
# scope list (appended before use of downstream steps; sets l3/l4 from above loops)
with open("work/muse_depthmaps/scope_cells.csv","w") as fh:
    fh.write("prog,filt,cell,in_l3,in_l4cell\n")
    for (prog,filt) in sorted(set(l3)|set(l4)):
        for cell in sorted(l3.get((prog,filt),set())|l4.get((prog,filt),set())):
            fh.write(f"{prog},{filt},{cell},{(prog,filt) in l3 and cell in l3[(prog,filt)]},{(prog,filt) in l4 and cell in l4[(prog,filt)]}\n")
print("scope written",flush=True)
