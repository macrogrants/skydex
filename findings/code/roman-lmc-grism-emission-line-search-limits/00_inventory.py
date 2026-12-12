import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Own inventory of program 1028 dispersed products from data/index/keys.tsv (no bucket re-list).
rows=[]
for line in open("data/index/keys.tsv"):
    k=line.split("\t")[0]
    if "/1028/L2/" in k and k.endswith("_cal.asdf"):
        rows.append(k)
import collections
c=collections.Counter()
for k in rows:
    el=[e for e in ("grism","prism","f146","f129") if "_"+e+"_cal" in k]
    c[el[0] if el else "?"]+=1
print(c)
gr=sorted(set(k.split("/")[-1].rsplit("_wfi",1)[0] for k in rows if "_grism_cal" in k))
print("grism exposures:",gr)
with open("work/muse_grism_lmc/inventory_1028.txt","w") as f:
    f.write("1028 L2 _cal counts by element: %s\n"%dict(c))
    f.write("grism exposure stems: %s\n"%gr)
    for k in sorted(rows):
        if "_grism_cal" in k: f.write(k+"\n")
print("wrote inventory_1028.txt")
