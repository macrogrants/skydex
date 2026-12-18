import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pandas as pd, numpy as np
W="work/muse_eclipticwidebin"; ID="roman-ecliptic-1020-1083-wide-cpm-pairs"
out=[]
def add(name,txt):
    out.append(f"### {name}\n"+str(txt).rstrip()+"\n")
for fn in ["canary_log.txt","cache_check.csv","simbad_control.txt","planted_test.txt","pixel_trigger.txt","pool_stats.csv","summary_counts.csv"]:
    p=f"{W}/{fn}"
    add(fn, open(p).read() if os.path.exists(p) else "NOT CHECKED (missing)")
ctrl=pd.read_csv(f"{W}/controls.csv")
add("controls_per_seed.csv",ctrl.to_string(index=False))
head=pd.read_csv(f"{W}/headline_candidates.csv")
add("headline_candidates.csv(full)",head.to_string(index=False))
try:
    flags=pd.read_csv(f"{W}/headline_flags.csv"); add("headline_flags.csv",flags.to_string(index=False))
except Exception: add("headline_flags.csv","NOT CHECKED (missing)")
pairs=pd.read_parquet(f"{W}/pairs_all.parquet")
ta=pairs[pairs.tier=="A"] if len(pairs) else pairs
if len(ta)<=300:
    add("pairs_all_tierA.csv",ta.to_string(index=False))
else:
    add("pairs_all_tierA.csv",f"Tier A count {len(ta)} exceeds the bundle cap; full list is rebuilt by run_all.sh (pairs_all.parquet in work, not staged). First 200 rows:\n"+ta.head(200).to_string(index=False))
for fn in ("simbad_headline.csv","pixel_log.csv","skydex_matches.csv"):
    p=f"{W}/{fn}"
    add(fn, open(p).read() if os.path.exists(p) else "NOT CHECKED (missing)")
add("skydex_log.txt",open(f"{W}/skydex_log.txt").read() if os.path.exists(f"{W}/skydex_log.txt") else "NOT CHECKED")
txt="\n".join(out)
if len(txt.encode())>440000:
    # stated cap: drop the tierA segment body beyond its note (rebuildable)
    print("WARNING bundle over cap bytes",len(txt.encode()))
os.makedirs(f"skydex/muse_eclipticwidebin/{ID}",exist_ok=True)
open(f"skydex/muse_eclipticwidebin/{ID}/tables.txt","w").write(txt)
print("bundle bytes",os.path.getsize(f"skydex/muse_eclipticwidebin/{ID}/tables.txt"))
print("DONE08")
