"""muse_lmcflatpix 00_manifest: frozen sub-selection from the muse_lmcskyflat
sample/frames tables (read-only reuse). Writes sample_flatpix.csv + report.
Selection (RULES.md, frozen 2026-12-14 before any gain statistic):
1006 per filter indices [0,2,3,5] of its 6 sample exposures (chronological);
1018 per epoch indices [0,2,4] of its 6 sample exposures per epoch.
Early half = first half of selected (1018: epoch A; late: epoch B)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sample=pd.read_csv("work/muse_lmcskyflat/sample.csv",dtype={"exp":str})
frames=pd.read_csv("work/muse_lmcskyflat/frames_new.csv",dtype={"exp":str})
rows=[]
for (prog,filt,epoch),g in sample.groupby(["prog","filt","epoch"],dropna=False,sort=True):
    g=g.sort_values("start").reset_index(drop=True)
    if prog==1018:
        idx=[0,2,4]
    else:
        idx=[0,2,3,5]
    sel=g.iloc[idx].copy()
    sel["sel_index"]=idx
    sel["half"]=["early"]*(len(sel)//2)+["late"]*(len(sel)-len(sel)//2) if False else None
    # half: first ceil? frozen: early = first 2 of 4 (1006) / epoch A 3 (1018)
    halves=[]
    for i,r in enumerate(sel.itertuples()):
        if prog==1018:
            halves.append("early" if str(r.epoch)=="A" else "late")
        else:
            halves.append("early" if i<2 else "late")
    sel["half"]=halves
    rows.append(sel)
out=pd.concat(rows,ignore_index=True).sort_values(["prog","filt","start"])
out.to_csv("work/muse_lmcflatpix/sample_flatpix.csv",index=False)
# frame coverage check (18 detectors each)
key=set(zip(frames.exp.astype(str),frames.det.astype(str),frames.filt.astype(str)))
bad=[(str(r.exp),d,str(r.filt)) for r in out.itertuples() for d in [f"wfi{i:02d}" for i in range(1,19)] if (str(r.exp),d,str(r.filt)) not in key]
lines=[f"exposures selected {len(out)} (1006 {int((out.prog==1006).sum())}, 1018 {int((out.prog==1018).sum())})",
       f"expected detector-exposures {len(out)*18}",
       f"groups {out.groupby(['prog','filt']).ngroups} (prog,filt) x18 det = {out.groupby(['prog','filt']).ngroups*18}",
       f"frames_new rows missing for selected: {len(bad)}"]
for prog,g in out.groupby("prog"):
    for filt,g2 in g.groupby("filt"):
        lines.append(f"{prog} {filt}: n={len(g2)} halves={dict(g2.half.value_counts())} exps={list(g2.exp)}")
if bad[:5]: lines.append(f"missing examples {bad[:5]}")
txt="\n".join(lines)+"\n"
open("work/muse_lmcflatpix/manifest_report.txt","w").write(txt)
print(txt)
