import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1043/"; LMW=ROOT+"/work/muse_1043persistencemap/"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv")
R1=pd.read_csv(LMW+"templates_table.csv"); M1=pd.read_csv(LMW+"median_table.csv")
AUD=pd.read_csv(W+"pair_audit.csv")
rows=[]
def ov(df,ts,smp,lag=None,lev="overall",grp="all"):
    q=df[(df.level==lev)&(df.group==grp)&(df["sample"]==smp)&(df.tilesamp==ts)]
    if lag is not None and "lag" in df.columns: q=q[q.lag==lag]
    return q.iloc[0] if len(q) else None
for ts in ("A","B"):
    for smp in ("primary","sat1618","nullpop"):
        m1=ov(M1,ts,smp); r1=ov(R1,ts,smp)
        for lag in (2,3):
            ml=ov(Md,ts,smp,lag); rl=ov(R,ts,smp,lag)
            dt=AUD[(AUD.samp==ts)&(AUD.lag==lag)].dt_from_pred_min
            rows.append(dict(tilesamp=ts,sample=smp,lag=lag,
                dt_from_pred_min_median=float(np.median(dt)) if len(dt) else np.nan,
                median_stack_A02_lag=float(ml.median_stack_A02_raw) if ml is not None else np.nan,
                median_stack_A02_lag1=float(m1.median_stack_A02_raw) if m1 is not None else np.nan,
                median_ratio_lag_over_lag1=float(ml.median_stack_A02_raw/m1.median_stack_A02_raw) if (ml is not None and m1 is not None and float(m1.median_stack_A02_raw)!=0) else np.nan,
                mean_stack_A02_lag=float(rl.A02_raw_nJy) if rl is not None else np.nan,
                mean_stack_A02_lag1=float(r1.A02_raw_nJy) if r1 is not None else np.nan,
                mean_ratio_lag_over_lag1=float(rl.A02_raw_nJy/r1.A02_raw_nJy) if (rl is not None and r1 is not None and float(r1.A02_raw_nJy)!=0) else np.nan,
                paired_med_A02_lag=float(rl.paired_med_A02) if rl is not None else np.nan))
D=pd.DataFrame(rows); D.to_csv(W+"decay_table.csv",index=False)
pd.set_option("display.width",250); print(D.to_string())
print("PR1412 quoted Sample-A lag2/lag1 centre-median ratios: AB<15 0.86, AB15-16 1.02 (quoted, not refit)")
