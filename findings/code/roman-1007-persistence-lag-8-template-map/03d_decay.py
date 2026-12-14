import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag8maps1007/"
R=pd.read_csv(W+"templates_table.csv")
R1=pd.read_csv(ROOT+"/work/muse_1007persistencemap/templates_table.csv")
rows=[]
for r in R[(R.level=="overall")].itertuples():
    q=R1[(R1.level=="overall")&(R1.batch==r.batch)&(R1["sample"]==r.sample)]
    if len(q):
        q=q.iloc[0]
        rows.append(dict(kind="template_median_ratio",lag=int(r.lag),batch=r.batch,sample=r.sample,
            lag_median_stack_A02=float(r.A02_median_stack_nJy),lag1_median_stack_A02=float(q.A02_median_stack_nJy),
            lag_mean_A02=float(r.A02_raw_nJy),lag1_mean_A02=float(q.A02_raw_nJy),
            ratio_median=float(r.A02_median_stack_nJy/q.A02_median_stack_nJy) if q.A02_median_stack_nJy else np.nan,
            ratio_mean=float(r.A02_raw_nJy/q.A02_raw_nJy) if q.A02_raw_nJy else np.nan,n_centre=int(r.n_centre_valid)))
# lag-3, lag-4, lag-5, lag-6 and lag-7 references (read-only prior map products, diagnostic)
for reflag,reflabel in ((3,"template_median_ratio_to_lag3"),(4,"template_median_ratio_to_lag4"),(5,"template_median_ratio_to_lag5"),(6,"template_median_ratio_to_lag6"),(7,"template_median_ratio_to_lag7")):
    try:
        RR=pd.read_csv(ROOT+"/work/muse_lag2maps1007/templates_table.csv" if reflag==3 else ROOT+"/work/muse_lag4maps1007/templates_table.csv" if reflag==4 else ROOT+"/work/muse_lag5maps1007/templates_table.csv" if reflag==5 else ROOT+"/work/muse_lag6maps1007/templates_table.csv" if reflag==6 else ROOT+"/work/muse_lag7maps1007/templates_table.csv")
        for r in R[(R.level=="overall")].itertuples():
            q=RR[(RR.level=="overall")&(RR.lag==reflag)&(RR.batch==r.batch)&(RR["sample"]==r.sample)]
            if len(q):
                q=q.iloc[0]
                rows.append(dict(kind=reflabel,lag=int(r.lag),batch=r.batch,sample=r.sample,
                    lag_median_stack_A02=float(r.A02_median_stack_nJy),lag1_median_stack_A02=float(q.A02_median_stack_nJy),
                    lag_mean_A02=float(r.A02_raw_nJy),lag1_mean_A02=float(q.A02_raw_nJy),
                    ratio_median=float(r.A02_median_stack_nJy/q.A02_median_stack_nJy) if q.A02_median_stack_nJy else np.nan,
                    ratio_mean=float(r.A02_raw_nJy/q.A02_raw_nJy) if q.A02_raw_nJy else np.nan,n_centre=int(r.n_centre_valid)))
    except Exception as _e:
        print("lag%d reference unavailable:"%reflag,_e)
T1=pd.read_csv(ROOT+"/work/muse_1007persistencemap/targets_all.csv",dtype={"pred_exp":str})
sc1=np.load(ROOT+"/work/muse_1007persistencemap/aperture_scalars.npz"); A1=sc1["A02"]; V1=sc1["valid"]
def paired(arr,valid,i):
    if not valid[i,0]: return np.nan
    cc=[arr[i,s] for s in (1,2) if valid[i,s]]
    return float(arr[i,0]-np.mean(cc)) if cc else np.nan
m1={}
for i,r in enumerate(T1.itertuples()):
    m1[(str(r.pred_exp),int(r.det),round(float(r.x),3),round(float(r.y),3))]=paired(A1,V1,i)
T=pd.read_csv(W+"targets_all.csv",dtype={"pred_exp":str}); sc=np.load(W+"aperture_scalars.npz"); A=sc["A02"]; V=sc["valid"]
for lag in (8,):
    for batch in ("A","C"):
        for smp in ("primary","bright","nullpop"):
            sel=[i for i,r in enumerate(T.itertuples()) if int(r.lag)==lag and r.batch==batch and r.mapsample==smp]
            p1=[]; pL=[]
            for i in sel:
                r=T.iloc[i]; a=m1.get((str(r.pred_exp),int(r.det),round(float(r.x),3),round(float(r.y),3)),np.nan); b=paired(A,V,i)
                if np.isfinite(a) and np.isfinite(b): p1.append(a); pL.append(b)
            p1=np.array(p1); pL=np.array(pL); m=p1>30
            rows.append(dict(kind="paired",lag=lag,batch=batch,sample=smp,
                lag_median_stack_A02=float(np.median(pL)) if len(pL) else np.nan,
                lag1_median_stack_A02=float(np.median(p1)) if len(p1) else np.nan,
                lag_mean_A02=np.nan,lag1_mean_A02=np.nan,
                ratio_median=float(np.median(pL)/np.median(p1)) if len(p1) and np.median(p1) else np.nan,
                ratio_mean=float(np.median(pL[m]/p1[m])) if m.sum() else np.nan,
                n_centre=int(len(p1)),n_F1gt30=int(m.sum())))
D=pd.DataFrame(rows); D.to_csv(W+"decay_table.csv",index=False); print(D.to_string())
