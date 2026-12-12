import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import requests
B="https://stpubdata.s3.amazonaws.com/"
OUT="./work/muse_orionvars/l4_1028"
os.makedirs(OUT,exist_ok=True)
keys=[]
for line in open("./data/index/keys.tsv"):
    if line.startswith("roman/public/1028/L4/r0102808009") and line.split("\t")[0].endswith("_cat.parquet"):
        keys.append(line.split("\t")[0])
print("keys",len(keys))
for k in sorted(keys):
    dest=os.path.join(OUT,os.path.basename(k))
    if os.path.exists(dest) and os.path.getsize(dest)>0: continue
    r=requests.get(B+k,timeout=300); r.raise_for_status()
    open(dest+".part","wb").write(r.content); os.replace(dest+".part",dest)
    print("got",dest,os.path.getsize(dest),flush=True)
print("DONE")
