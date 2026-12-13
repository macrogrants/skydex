import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, time, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R, vlib_copy as V
OUT=os.path.join(R.WORK,"results"); os.makedirs(OUT,exist_ok=True)
th=json.load(open(os.path.join(OUT,"thresholds.json"))); Z0=float(th["Z0"]); print("Z0",Z0,flush=True)
allrows=[]; t00=time.time()
for di in range(1,19):
    det="wfi%02d"%di
    _all,pool=R.load_pool(det,1)
    mt=np.load(os.path.join(R.S1,det+"_d1_meta.npz")); t=mt["t"]; good=mt["good"]; tg=t[good]; T=float(mt["T"])
    Q,npar,_nu=R.get_Q(det,good,1)
    row=R.row_index(det,1)
    r=np.load(os.path.join(R.S1,det+"_d1_r.npy"),mmap_mode="r")
    idx=np.array([row[int(s)] for s in pool.sid.values])
    y=np.array(r[idx][:,good],"f8")
    gls=R.GLSLite(tg,Q,npar)
    b=gls.best(y.astype("f4"))
    A1=np.full(len(y),np.nan)
    for s0 in range(0,len(y),4000):
        sl=slice(s0,min(len(y),s0+4000))
        c,_rss,_nn,_extra=V.sinfit(tg,y[sl],b["f"][sl],nharm=1,Q=Q)
        A1[sl]=np.hypot(c[:,1],c[:,2])
    df=pool[["det","sid","ra","dec","mag","med","sig","x","y","nn","col"]].copy()
    df["f_best"]=b["f"]; df["P_best"]=1/b["f"]; df["Z"]=b["Z"]; df["p"]=b["p"]; df["ret"]=b["ret"]; df["A1"]=A1
    df["pre_pass"]=(df.Z>=Z0)&(df.A1>=0.035)&(df.P_best>=R.P_CLAIM_LO)&(df.P_best<=R.P_CLAIM_HI)
    print(det,"pool",len(df),"pre_pass",int(df.pre_pass.sum()),"elapsed",round(time.time()-t00,1),flush=True)
    ii=np.where(df.pre_pass.values)[0]
    if len(ii):
        F=R.refine_features(tg,y[ii],df.f_best.values[ii],T,Q,npar)
        feat=pd.DataFrame(F,index=df.index[ii])
        cov=np.zeros(len(ii))
        for k,i in enumerate(ii):
            ph=(tg*F["f_ref"][k])%1.0; ok=np.isfinite(y[i])
            bins=np.unique(np.minimum((ph[ok]*10).astype(int),9)); cov[k]=len(bins)/10.0
        feat["phase_cov"]=cov
        sr=np.full(len(ii),np.nan); sdp=np.full(len(ii),np.nan)
        for k,i in enumerate(ii):
            if 1.0/F["f_ref"][k]<=T/2:
                rat,dph=V.split_test(tg,y[i:i+1],np.array([F["f_ref"][k]]),np.ones(len(tg),bool),Q=Q)
                sr[k]=rat[0]; sdp[k]=dph[0]
        feat["split_ratio"]=sr; feat["split_dph"]=sdp
        df=df.drop(columns=["A1"],errors="ignore"); feat=feat.drop(columns=["nn"],errors="ignore"); df=df.join(feat)
    if "f_ref" not in df: df["f_ref"]=df["f_best"]
    else: df["f_ref"]=df["f_ref"].fillna(df["f_best"])
    df["P_ref"]=1/df["f_ref"]
    df.to_parquet(os.path.join(OUT,"pool_"+det+".parquet"))
    allrows.append(df)
    pd.concat(allrows).to_parquet(os.path.join(OUT,"pool_all_pre.parquet"))
print("done",time.time()-t00)
