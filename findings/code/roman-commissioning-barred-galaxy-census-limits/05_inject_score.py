"""Score injections with the identical frozen classifier (barclass). Reads truth only here, after generation.
usage: 05_inject_score.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_barfrac"); from barclass import moments, classify
T=pd.read_csv("work/muse_barfrac/inject_truth.csv"); rows=[]
for t in T.itertuples():
    z=np.load(f"work/muse_barfrac/inject/{t.code}.npz"); m=moments(z["s_f158"],float(t.r50_cat)); c,why=classify(m)
    rows.append(dict(code=t.code,truly_barred=t.truly_barred,pred=c,e_in=m["e_in"],e_out=m["e_out"],pa_diff=m["pa_diff"],correct=bool((c=="bar_clear")==bool(t.truly_barred))))
R=pd.DataFrame(rows); R.to_csv("work/muse_barfrac/inject_scored.csv",index=False); print(R.to_string(index=False))
bar=R[R.truly_barred]; un=R[~R.truly_barred]
print(f"barred recovery bar_clear {int((bar.pred==chr(98)+chr(97)+chr(114)+chr(95)+chr(99)+chr(108)+chr(101)+chr(97)+chr(114)).sum())}/{len(bar)} ; unbarred false bar_clear {int((un.pred==chr(98)+chr(97)+chr(114)+chr(95)+chr(99)+chr(108)+chr(101)+chr(97)+chr(114)).sum())}/{len(un)}")
