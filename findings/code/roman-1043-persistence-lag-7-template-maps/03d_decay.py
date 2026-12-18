import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag7maps1043/"; LMW=ROOT+"/work/muse_1043persistencemap/"; L2W=ROOT+"/work/muse_lag2maps1043/"
L4W=ROOT+"/work/muse_lag4maps1043/"; L5W=ROOT+"/work/muse_lag5maps1043/"; L6W=ROOT+"/work/muse_lag6maps1043/"
R=pd.read_csv(W+"templates_table.csv"); Md=pd.read_csv(W+"median_table.csv")
R1=pd.read_csv(LMW+"templates_table.csv"); M1=pd.read_csv(LMW+"median_table.csv")
M23=pd.read_csv(L2W+"median_table.csv"); R23=pd.read_csv(L2W+"templates_table.csv")
M4=pd.read_csv(L4W+"median_table.csv"); R4=pd.read_csv(L4W+"templates_table.csv")
M5=pd.read_csv(L5W+"median_table.csv"); R5=pd.read_csv(L5W+"templates_table.csv")
M6=pd.read_csv(L6W+"median_table.csv"); R6=pd.read_csv(L6W+"templates_table.csv")
AUD=pd.read_csv(W+"pair_audit.csv")
rows=[]
def ov(df,ts,smp,lag=None,lev="overall",grp="all"):
    q=df[(df.level==lev)&(df.group==grp)&(df["sample"]==smp)&(df.tilesamp==ts)]
    if lag is not None and "lag" in df.columns: q=q[q.lag==lag]
    return q.iloc[0] if len(q) else None
def ratio(a,b):
    return float(a/b) if (a is not None and b is not None and np.isfinite(a) and np.isfinite(b) and float(b)!=0) else np.nan
for ts in ("A","B"):
    for smp in ("primary","sat1618","nullpop"):
        m1=ov(M1,ts,smp); r1=ov(R1,ts,smp)
        m2=ov(M23,ts,smp,2); m3=ov(M23,ts,smp,3)
        m4=ov(M4,ts,smp,4); m5=ov(M5,ts,smp,5); m6=ov(M6,ts,smp,6)
        ml=ov(Md,ts,smp,7); rl=ov(R,ts,smp,7)
        dt=AUD[(AUD.samp==ts)].dt_from_pred_min
        isA = (ts=="A")
        def med(q): return float(q.median_stack_A02_raw) if q is not None else np.nan
        def meanv(q): return float(q.A02_raw_nJy) if q is not None else np.nan
        rows.append(dict(tilesamp=ts,sample=smp,lag=7,
            dt_from_pred_min_median=float(np.median(dt)) if len(dt) else np.nan,
            median_stack_A02_lag7=med(ml),
            median_stack_A02_lag1=med(m1), median_stack_A02_lag2=med(m2), median_stack_A02_lag3=med(m3),
            median_stack_A02_lag4=med(m4), median_stack_A02_lag5=med(m5), median_stack_A02_lag6=med(m6),
            median_ratio_lag7_over_lag1=ratio(med(ml),med(m1)) if isA else np.nan,
            median_ratio_lag7_over_lag2=ratio(med(ml),med(m2)) if isA else np.nan,
            median_ratio_lag7_over_lag3=ratio(med(ml),med(m3)) if isA else np.nan,
            median_ratio_lag7_over_lag4=ratio(med(ml),med(m4)) if isA else np.nan,
            median_ratio_lag7_over_lag5=ratio(med(ml),med(m5)) if isA else np.nan,
            median_ratio_lag7_over_lag6=ratio(med(ml),med(m6)) if isA else np.nan,
            mean_stack_A02_lag7=meanv(rl),
            mean_stack_A02_lag1=meanv(r1), mean_stack_A02_lag6=meanv(ov(R6,ts,smp,6)),
            mean_ratio_lag7_over_lag1=ratio(meanv(rl),meanv(r1)) if isA else np.nan,
            mean_ratio_lag7_over_lag6=ratio(meanv(rl),meanv(ov(R6,ts,smp,6))) if isA else np.nan,
            paired_med_A02_lag7=float(rl.paired_med_A02) if rl is not None else np.nan,
            ratio_note="Sample A diagnostic only" if isA else "Sample B days-lag bracket: ratios not applicable, not interpreted"))
D=pd.DataFrame(rows); D.to_csv(W+"decay_table.csv",index=False)
pd.set_option("display.width",250); print(D.to_string())
print("PR1412 quoted Sample-A lag2/lag1 centre-median ratios: AB<15 0.86, AB15-16 1.02 (quoted, not refit)")
print("Lag-1/2/3/4/5/6 median references from muse_1043persistencemap/muse_lag2maps1043/muse_lag4maps1043/muse_lag5maps1043/muse_lag6maps1043 tables (read-only)")
