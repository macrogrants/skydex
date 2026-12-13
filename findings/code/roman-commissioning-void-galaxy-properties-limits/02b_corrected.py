import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Corrected within-stratum-weighted median-diff test (RULES amendment A5).
Same seeds/strata/centre draws as 02_stats for random apertures."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
SEED=20261213; NPERM=999; NRAND=200; R=4.0
def mbins(m): return np.clip(((np.asarray(m)-18.0)/0.5).astype(int),0,11)
def codes_for(df,mode):
    db=df.depth_bin.values.astype(int)
    return db.copy() if mode=="depth" else mbins(df.m158.values)*4+db
def get_var(df,name):
    if name=="log10r50": return np.log10(np.where(df.r50.values>0,df.r50.values,np.nan))
    return df[name].values.astype(float)
def wstat(vals,vmask,codes):
    num=0.0; den=0.0; used=0
    for c in np.unique(codes):
        m=codes==c; vv=vals[m&vmask]; cc=vals[m&~vmask]
        if len(vv)==0 or len(cc)==0: continue
        w=(len(vv)*len(cc))/(len(vv)+len(cc)); num+=w*(np.median(vv)-np.median(cc)); den+=w; used+=1
    return (num/den if den>0 else np.nan), used
rows=[]; crow=[]
for prog in ("1049","1062","1084"):
    df=pd.read_parquet(f"work/muse_voidgal/field_{prog}.parquet")
    cen=pd.read_csv(f"work/muse_voidgal/centres_{prog}.csv")
    searched=df.in_searched.values; invoid=df.in_void.values&searched; ctrl=searched&~df.in_void.values
    for db in range(4):
        crow.append(dict(prog=prog,depth_bin=db,n_void_centres=int((cen.void_full.values&(cen.depth_bin.values==db)).sum()),
            n_nonvoid_centres=int((~cen.void_full.values&(cen.depth_bin.values==db)).sum())))
    rng=np.random.default_rng(SEED+int(prog))
    gtree=cKDTree(np.column_stack([df.x.values,df.y.values]))
    elig_xy=cen[["x","y"]].values; isvoid_c=cen.void_full.values.astype(bool)
    vardefs={"m158":(get_var(df,"m158"),"depth"),"C1":(get_var(df,"C1"),"full"),"log10r50":(get_var(df,"log10r50"),"full")}
    # random trials (same draws as 02: rng fresh per field, strata order 0..3)
    trials={k:[] for k in vardefs}; fb_trials=0
    for t in range(NRAND):
        chosen=[]; fb=False
        for db in range(4):
            kv=int((isvoid_c&(cen.depth_bin.values==db)).sum())
            pool=np.where(~isvoid_c&(cen.depth_bin.values==db))[0]
            if kv==0: continue
            if len(pool)>=kv: chosen.append(rng.choice(pool,size=kv,replace=False))
            else:
                fb=True; chosen.append(pool.copy()); need=kv-len(pool)
                others=np.where(~isvoid_c)[0]; others=np.setdiff1d(others,np.concatenate(chosen) if chosen else others[:0])
                if need>0 and len(others): chosen.append(rng.choice(others,size=min(need,len(others)),replace=False))
        if fb: fb_trials+=1
        ch=np.concatenate(chosen); idxs=gtree.query_ball_point(elig_xy[ch],r=R)
        union=np.unique(np.concatenate(idxs)) if len(idxs) else np.empty(0,dtype=int)
        umask=np.zeros(len(df),bool); umask[union]=True
        for vn,(vals,mode) in vardefs.items():
            fin=np.isfinite(vals); sub=searched&fin
            # statistic on union vs control within searched finite universe: build masks on sub
            idx=np.where(sub)[0]
            vm=np.isin(idx,union); cm=ctrl[idx]
            # wstat expects vals/vm/codes on a common array where ~vmask = control; restrict to union|ctrl
            keep=vm|cm
            st,_=wstat(vals[idx][keep],vm[keep],codes_for(df,mode)[idx][keep])
            trials[vn].append(st)
    print(prog,"corrected rand done fb",fb_trials,flush=True)
    for vn,(vals,mode) in vardefs.items():
        fin=np.isfinite(vals); idx=np.where(searched&fin)[0]
        vmask=invoid[idx]; codes=codes_for(df,mode)[idx]; vsub=vals[idx]
        obs,used=wstat(vsub,vmask,codes)
        strata=[]
        for c in np.unique(codes):
            ii=np.where(codes==c)[0]; kv=int(vmask[ii].sum())
            if kv>0: strata.append((ii,kv))
        perms=np.empty(NPERM)
        for i in range(NPERM):
            ch=np.concatenate([rng.choice(ii,size=kv,replace=False) for ii,kv in strata])
            m=np.zeros(len(idx),bool); m[ch]=True
            perms[i],_=wstat(vsub,m,codes)
        med=float(np.median(perms)); p=float((1+np.sum(np.abs(perms-med)>=abs(obs-med)))/(NPERM+1))
        arr=np.array(trials[vn],float); tmed=float(np.median(arr))
        rp=float((1+np.sum(np.abs(arr-tmed)>=abs(obs-tmed)))/(len(arr)+1))
        rows.append(dict(prog=prog,variable=vn,wstat_diff=float(obs),n_strata_used=int(used),
            perm_sd_corr=float(np.std(perms,ddof=1)),perm_p_corr=p,perm_median_corr=med,
            random_p_corr=rp,random_median_corr=tmed,random_sd_corr=float(np.std(arr,ddof=1)),
            random_q025=float(np.quantile(arr,0.025)),random_q975=float(np.quantile(arr,0.975)),
            fallback_trials=int(fb_trials)))
        print(prog,vn,"wstat=%.4f perm_p=%.4f rand_p=%.4f"%(obs,p,rp),flush=True)
pd.DataFrame(rows).to_csv("work/muse_voidgal/stats_corrected.csv",index=False)
pd.DataFrame(crow).to_csv("work/muse_voidgal/centre_strata.csv",index=False)
print("DONE 02b")
