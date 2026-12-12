import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json, re
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_xray"
lines=[]
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); lines.append(s)
for prog in ["1049","1062"]:
    fp=json.load(open(f"{OUT}/footprint_{prog}.json")); O=pd.read_csv(f"{OUT}/match_dedup_all_{prog}.csv"); R=O[O["shift"]==0]
    say(f"=== {prog} footprint cell-union area {fp['area_deg2']:.3f} deg2, cells {fp['n_cells']}, SIMBAD X in box {fp['n_box']}, in footprint {fp['n_foot']}")
    for sh in range(5):
        s=O[(O["shift"]==sh)&(O.in_footprint)]
        say(f" shift{sh} n_infp={len(s)} le1={int((s.sep_nearest<=1).sum())} le2={int((s.sep_nearest<=2).sum())} le3={int((s.sep_nearest<=3).sum())} le10={int((s.sep_nearest<=10).sum())}")
    shmean=np.mean([int((O[(O["shift"]==sh)&(O.in_footprint)].sep_nearest<=1).sum()) for sh in range(1,5)])
    say(f" excess le1 = real{int((R.sep_nearest<=1).sum())} - shiftedmean{shmean:.2f} = {int((R.sep_nearest<=1).sum())-shmean:.1f}")
    # epochs present
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv")
    say(f" epochs: visits/filts in meta: {sorted(meta.filt.unique())}, t_mean {meta.t_mean.min()} .. {meta.t_mean.max()}, visit codes {meta.visit.nunique()}")
    # variables/red
    nv=[]; red=[]
    for _,r in R[R.match3].iterrows():
        fi=json.loads(r.filtinfo_json)
        for f,info in fi.items():
            if info.get("var") and info["var"]["is_var"]: nv.append((r.main_id,f,round(float(r.sep_nearest),2),info["var"]["dmag"],info["var"]["sig"]))
        if "f062" in fi and "f158" in fi and fi["f062"]["mag"]-fi["f158"]["mag"]>1.5: red.append((r.main_id,round(fi["f062"]["mag"]-fi["f158"]["mag"],2)))
    say(f" match3 variable-flagged {len(nv)}: {nv}")
    say(f" match3 red(F062-F158>1.5) {len(red)}: {red}")
C=pd.read_csv(f"{OUT}/classification_match3.csv")
say("classification_match3 rows",len(C),"simbad FAILED",int(C.simbad_status.ne("OK").sum()),"ned FAILED",int(C.ned_status.ne("OK").sum()))
def nearest_type(txt):
    best=None
    for e in str(txt).split("; "):
        m=re.search(r"\(([^,]+),([0-9.]+)",e)
        if m and (best is None or float(m.group(2))<best[1]): best=(m.group(1),float(m.group(2)))
    return best
for prog,g in C.groupby("prog"):
    from collections import Counter
    ts=[nearest_type(t) for t in g.simbad_cone]
    say(prog,"nearest SIMBAD type <=1arcsec:",Counter([t[0] if t and t[1]<=1 else None for t in ts]))
open(f"{OUT}/summary.txt","w").write("\n".join(lines))
# figure: sep bins real vs shifted mean, 1049
O=pd.read_csv(f"{OUT}/match_dedup_all_1049.csv")
bins=[0,0.5,1,1.5,2,3,5,10]
def hist(s):
    h,_=np.histogram(s.sep_nearest[s.in_footprint],bins=bins); return h
real=hist(O[O["shift"]==0]); shifts=np.array([hist(O[O["shift"]==sh]) for sh in range(1,5)]); sm=shifts.mean(axis=0); se=shifts.std(axis=0)
fig,ax=plt.subplots(figsize=(7,4.2))
x=np.arange(len(bins)-1); w=0.38
ax.bar(x-w/2,real,w,label="real positions (113 X sources)")
ax.bar(x+w/2,sm,w,yerr=se,capsize=3,label="shifted +-40 arcsec controls (mean +- sd, 4 shifts)")
ax.set_xticks(x); ax.set_xticklabels([f"{bins[i]}-{bins[i+1]}" for i in range(len(bins)-1)])
ax.set_xlabel("separation to nearest deduplicated Roman source (arcsec)"); ax.set_ylabel("count")
ax.set_title("COSMOS (1049): real vs shifted separation counts")
ax.legend(); fig.tight_layout(); fig.savefig(f"{OUT}/fig_sep_hist_1049.png",dpi=110)
print("fig saved", os.path.getsize(f"{OUT}/fig_sep_hist_1049.png"))
