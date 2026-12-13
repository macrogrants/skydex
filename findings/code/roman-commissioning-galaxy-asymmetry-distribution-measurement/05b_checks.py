"""Skydex index check for the 10 highest-A examples (illustration only, RULES.md).
usage: 05b_checks.py  (runs code/skydex/match.py --csv on the top-10 table)"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import subprocess, sys
import numpy as np, pandas as pd
M=pd.read_csv("work/muse_galasym/measure.csv",dtype={"prog":str})
ok=M[(M.status=="OK")&np.isfinite(M.A)].copy()
top=ok.sort_values("A",ascending=False).head(10)
top[["code","ra","dec"]].to_csv("work/muse_galasym/skydex_input.csv",index=False)
top.to_csv("work/muse_galasym/topA.csv",index=False)
r=subprocess.run([sys.executable,"code/skydex/match.py","--csv","work/muse_galasym/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","code","--radius","10","--out","work/muse_galasym/skydex_topA.csv"],capture_output=True,text=True)
open("work/muse_galasym/skydex_checks_log.txt","w").write(r.stdout+"\n"+r.stderr)
print(r.stdout); print(r.stderr)
# PR741 clear mergers: known positions from the published entry table (classifications.csv)
try:
    C=pd.read_csv("work/muse_mergers/classifications.csv")
    clear=C[C["class"]=="clear_merger"] if "class" in C.columns else C.iloc[0:0]
    lines=[f"PR741 clear_merger rows in classifications.csv: {len(clear)}"]
    for r_ in top.itertuples():
        if len(clear):
            d=np.hypot((clear.ra.values-float(r_.ra))*np.cos(np.radians(float(r_.dec))), clear.dec.values-float(r_.dec))*3600
            lines.append(f"{r_.code}: nearest PR741 clear merger {d.min():.1f} arcsec")
    open("work/muse_galasym/pr741_overlap.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
except Exception as e:
    open("work/muse_galasym/pr741_overlap.txt","w").write(f"not checked: {e!r}\n")
    print("PR741 overlap not checked:",repr(e))
