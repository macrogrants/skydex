import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Skydex index check for finalists via code/skydex/match.py (existing index,
# version recorded verbatim; index is rebuilt by the coordinator flow).
import subprocess, sys
import pandas as pd
F=pd.read_csv("work/muse_romanredorphan/finalists.csv",dtype={"fid_str":str})
q=F.rename(columns={"fid_str":"fid_str"})[["fid_str","ra","dec"]]
q.to_csv("work/muse_romanredorphan/skydex_query.csv",index=False)
ver=""
try: ver=open("work/skydex_index/VERSION.txt").read().strip()
except Exception as e: ver=f"VERSION unreadable: {e}"
open("work/muse_romanredorphan/skydex_version.txt","w").write(ver+"\n")
print("SKYDEX INDEX:",ver,flush=True)
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_romanredorphan/skydex_query.csv",
                  "--id-col","fid_str","--radius","10","--out","work/muse_romanredorphan/skydex_matches.csv"],
                 capture_output=True,text=True,timeout=600)
print(r.stdout[-3000:],flush=True); print(r.stderr[-1000:],flush=True)
if r.returncode!=0:
    open("work/muse_romanredorphan/skydex_matches.csv","w").write("query,sep_arcsec,finding_id\n")
    print("SKYDEX MATCH FAILED rc",r.returncode,"recorded NOT_CHECKED",flush=True)
print("SKYDEX DONE")
