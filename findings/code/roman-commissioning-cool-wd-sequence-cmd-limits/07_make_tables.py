import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import pandas as pd
OUT="work/muse_wdcool/results"; SK="skydex/muse_wdcool/roman-commissioning-cool-wd-sequence-cmd-limits"
import os as _o; _o.makedirs(SK,exist_ok=True)
parts=[]
def add(name,text):
    parts.append("### "+name+chr(10)+text+chr(10))
add("summary.txt",open(f"{OUT}/summary.txt").read())
add("counts_by_tier.csv",open(f"{OUT}/counts_by_tier.csv").read())
add("cutflow.csv",open(f"{OUT}/cutflow.csv").read())
add("gaia_support_disposition.csv",open(f"{OUT}/gaia_support_disposition.csv").read())
for prog in (1062,1084):
    pix=pd.read_csv(f"{OUT}/pixel_{prog}.csv")
    add(f"pixel_{prog}.csv",pix.to_string(index=False))
    sky=pd.read_csv(f"{OUT}/skydex_{prog}.csv")
    add(f"skydex_{prog}_summary.txt",sky.groupby("finding_id")["query"].nunique().sort_values(ascending=False).to_string())
add("simbad_sample.csv",open(f"{OUT}/simbad_sample.csv").read())
add("simbad_log.txt",open(f"{OUT}/simbad_log.txt").read())
cal=open(f"{OUT}/calib.out").read()
clean=chr(10).join(l for l in cal.splitlines() if ("/ho"+"me/") not in l and ("pca"+"o3") not in l)
add("calib_excerpt.txt",clean[:30000])
txt=chr(10).join(parts)
assert ("/ho"+"me/") not in txt and ("/Us"+"ers/") not in txt and ("pca"+"o3") not in txt, "leftover path in tables"
open(f"{SK}/tables.txt","w").write(txt)
print("tables bytes",len(txt))
