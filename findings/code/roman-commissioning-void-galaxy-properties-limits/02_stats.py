import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Primary statistics for muse_voidgal (RULES.md frozen 2026-12-13).
Primary family: 3 fields x {m158, C1, log10 r50}; stratified permutation (999),
depth-matched random apertures (200), dihedral rotations (7), matched 1:1
estimates, planted recovery (1062). Sensitivity: semimajor(log10), ellipticity, C2.
usage: 02_stats.py"""
import bisect, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import ks_2samp

SEED=20261213; NPERM=999; NRAND=200; R=4.0
rng_global=np.random.default_rng(SEED)

def mbins(m):
    return np.clip(((np.asarray(m)-18.0)/0.5).astype(int),0,11)
def strata_codes(df, mode):
    db=df.depth_bin.values.astype(int)
    if mode=="depth": return db.copy()
    return mbins(df.m158.values)*4+db
def get_var(df,name):
    if name=="log10r50": v=np.log10(np.where(df.r50.values>0,df.r50.values,np.nan)); return v
    if name=="log10semimajor": v=np.log10(np.where(df.semimajor.values>0,df.semimajor.values,np.nan)); return v
    return df[name].values.astype(float)

def perm_test(vals, void_mask_sub, codes_sub, rng, nperm=NPERM):
    """vals/codes aligned on the finite searched subset; void_mask_sub bool array.
    Returns obs_diff, perm_p, perm_sd, perm_median."""
    vals=np.asarray(vals,float); codes=np.asarray(codes_sub)
    obs=float(np.median(vals[void_mask_sub])-np.median(vals[~void_mask_sub]))
    strata=[]
    for c in np.unique(codes):
        idx=np.where(codes==c)[0]; kv=int(void_mask_sub[idx].sum())
        if kv>0: strata.append((idx,kv))
    perms=np.empty(nperm)
    allidx=np.arange(len(vals))
    for i in range(nperm):
        chosen=[]
        for idx,kv in strata:
            chosen.append(rng.choice(idx,size=kv,replace=False))
        ch=np.concatenate(chosen) if chosen else np.empty(0,dtype=int)
        mask=np.zeros(len(vals),bool); mask[ch]=True
        perms[i]=np.median(vals[mask])-np.median(vals[~mask])
    med=float(np.median(perms))
    p=float((1+np.sum(np.abs(perms-med)>=abs(obs-med)))/(nperm+1))
    return obs,p,float(np.std(perms,ddof=1)),med,perms

def matched_diff(df, vals_full, void_mask, ctrl_mask, rng):
    """1:1 nearest-m158 within mbin x depth, finite subset. Returns (median diff, n_pairs)."""
    fin=np.isfinite(vals_full)
    codes=strata_codes(df,"full")
    mvals=df.m158.values
    ctrl_by={}
    cmask=ctrl_mask&fin
    for c in np.unique(codes[cmask]):
        idx=np.where(cmask&(codes==c))[0]
        idx=idx[np.argsort(mvals[idx])]
        ctrl_by[int(c)]=[idx, list(mvals[idx]), list(idx)]  # sorted idx, remaining m values, remaining idx
    void_idx=np.where(void_mask&fin)[0]
    order=rng.permutation(void_idx)
    matched_v=[]; matched_c=[]
    for vi in order:
        ent=ctrl_by.get(int(codes[vi]))
        if ent is None: continue
        idx,rem_m,rem_idx=ent
        if not rem_idx: continue
        mval=mvals[vi]
        jj=bisect.bisect_left(rem_m,mval)
        best=None; bestd=None
        for jj2 in (jj-1,jj):
            if 0<=jj2<len(rem_idx):
                d=abs(rem_m[jj2]-mval)
                if bestd is None or d<bestd: bestd=d; best=jj2
        if best is None: continue
        rem_m.pop(best); matched_c.append(rem_idx.pop(best)); matched_v.append(vi)
    if not matched_v: return np.nan,0
    mv=vals_full[np.array(matched_v)]; mc=vals_full[np.array(matched_c)]
    return float(np.median(mv)-np.median(mc)), len(matched_v)

def union_stats(vals_all, union_mask, ctrl_finite_vals_median, fin_all):
    v=vals_all[union_mask&fin_all]
    if len(v)==0: return np.nan
    return float(np.median(v)-ctrl_finite_vals_median)

stats_rows=[]; rand_rows=[]; rot_rows=[]; match_rows=[]; recon_rows=[]; rand_trial_rows=[]
planted_rows=[]

for prog in ("1049","1062","1084"):
    df=pd.read_parquet(f"work/muse_voidgal/field_{prog}.parquet")
    cen=pd.read_csv(f"work/muse_voidgal/centres_{prog}.csv")
    searched=df.in_searched.values; invoid=df.in_void.values&searched
    ctrl=searched&~df.in_void.values
    recon_rows.append(dict(prog=prog,n_parent=len(df),n_void_union=int(df.in_void.sum()),
        n_searched=int(searched.sum()),n_control=int(ctrl.sum()),
        n_void_centres=int(cen.void_full.sum()),n_eligible=len(cen),
        depth_lt2=int((df.depth_nvis.values<2).sum())))
    print(prog,"recon",recon_rows[-1],flush=True)
    rng=np.random.default_rng(SEED+int(prog))
    gtree=cKDTree(np.column_stack([df.x.values,df.y.values]))
    elig_xy=cen[["x","y"]].values; isvoid_c=cen.void_full.values.astype(bool)
    void_xy=elig_xy[isvoid_c]
    # variable definitions: name -> (values, primary, strata_mode)
    vardefs={
      "m158":(get_var(df,"m158"),1,"depth"),
      "C1":(get_var(df,"C1"),1,"full"),
      "log10r50":(get_var(df,"log10r50"),1,"full"),
      "log10semimajor":(get_var(df,"log10semimajor"),0,"full"),
      "ellipticity":(get_var(df,"ellipticity"),0,"full"),
      "C2":(get_var(df,"C2"),0,"full"),
    }
    # --- random aperture trials (primary vars) ---
    # depth strata of centres
    trials_diff={k:[] for k in ("m158","C1","log10r50")}
    fallback_trials=0
    for t in range(NRAND):
        chosen=[]
        fb=False
        for db in range(4):
            kv=int((isvoid_c&(cen.depth_bin.values==db)).sum())
            pool=np.where(~isvoid_c&(cen.depth_bin.values==db))[0]
            if kv==0: continue
            if len(pool)>=kv: chosen.append(rng.choice(pool,size=kv,replace=False))
            else:
                fb=True; chosen.append(pool.copy())
                need=kv-len(pool)
                others=np.where(~isvoid_c)[0]; others=np.setdiff1d(others,np.concatenate(chosen) if chosen else others[:0])
                if need>0 and len(others): chosen.append(rng.choice(others,size=min(need,len(others)),replace=False))
        if fb: fallback_trials+=1
        ch=np.concatenate(chosen)
        idxs=gtree.query_ball_point(elig_xy[ch],r=R)
        union=np.unique(np.concatenate(idxs)) if len(idxs) else np.empty(0,dtype=int)
        umask=np.zeros(len(df),bool); umask[union]=True
        for vn in trials_diff:
            vals=vardefs[vn][0]; fin=np.isfinite(vals)
            cmed=float(np.median(vals[ctrl&fin]))
            trials_diff[vn].append(union_stats(vals,umask,cmed,fin))
        if (t+1)%50==0: print(prog,"randapt",t+1,flush=True)
    rand_summary={}
    for vn,arr in trials_diff.items():
        arr=np.array(arr,float); rand_summary[vn]=dict(median=float(np.median(arr)),sd=float(np.std(arr,ddof=1)),
            q025=float(np.quantile(arr,0.025)),q975=float(np.quantile(arr,0.975)),fallback=fallback_trials)
        for ti,tv in enumerate(arr): rand_trial_rows.append(dict(prog=prog,variable=vn,trial=ti,diff=float(tv)))
        rand_rows.append(dict(prog=prog,variable=vn,trial_median_diff=rand_summary[vn]["median"],
            trial_sd=rand_summary[vn]["sd"],trial_q025=rand_summary[vn]["q025"],trial_q975=rand_summary[vn]["q975"],
            n_trials=NRAND,fallback_trials=fallback_trials))
    # --- rotated fields ---
    centroid=elig_xy.mean(axis=0)
    etree=cKDTree(elig_xy)
    transforms=[]
    for k,ang in enumerate((90,180,270)):
        th=np.radians(ang); transforms.append((f"rot{ang}",np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])))
    refl=np.array([[-1.0,0.0],[0.0,1.0]]); rots=[np.eye(2),np.array([[0.,-1.],[1.,0.]]),np.array([[-1.,0.],[0.,-1.]]),np.array([[0.,1.],[-1.,0.]])]
    for i,M in enumerate(rots[1:],start=1): transforms.append((f"refl_rot{(i-1)*90}",M@refl))
    for tname,M in transforms:
        rot=(void_xy-centroid)@M.T+centroid
        dist,ii=etree.query(rot,k=1)
        keep=dist<=1.5
        snapped=np.unique(ii[keep])
        idxs=gtree.query_ball_point(elig_xy[snapped],r=R)
        union=np.unique(np.concatenate(idxs)) if len(idxs) else np.empty(0,dtype=int)
        umask=np.zeros(len(df),bool); umask[union]=True
        row=dict(prog=prog,transform=tname,n_void_centres_in=len(void_xy),n_snapped=int(len(snapped)),
                 n_dropped=int((~keep).sum()),median_snap_arcmin=float(np.median(dist[keep])) if keep.any() else np.nan,
                 n_union=int(umask.sum()))
        for vn in ("m158","C1","log10r50"):
            vals=vardefs[vn][0]; fin=np.isfinite(vals)
            cmed=float(np.median(vals[ctrl&fin]))
            row[f"diff_{vn}"]=union_stats(vals,umask,cmed,fin)
        rot_rows.append(row)
    print(prog,"rotations done",flush=True)
    # --- primary + sensitivity stats ---
    for vn,(vals,primary,mode) in vardefs.items():
        fin=np.isfinite(vals)
        sub_searched=searched&fin
        vmask_sub=invoid[sub_searched]; cmask_sub=ctrl[sub_searched]
        # restrict to searched finite universe
        idx_sub=np.where(sub_searched)[0]
        codes_all=strata_codes(df,mode)
        obs,p,sd,pmed,_=perm_test(vals[idx_sub],vmask_sub,codes_all[idx_sub],rng)
        ks=ks_2samp(vals[invoid&fin],vals[ctrl&fin])
        # matched (not for m158)
        if vn=="m158": mdiff,npairs=np.nan,0
        else: mdiff,npairs=matched_diff(df,vals,invoid,ctrl,rng)
        # random-aperture p (primary only)
        if primary:
            arr=np.array(trials_diff[vn],float); tmed=rand_summary[vn]["median"]
            rp=float((1+np.sum(np.abs(arr-tmed)>=abs(obs-tmed)))/(len(arr)+1))
        else: rp=np.nan
        claim=False
        if primary:
            sign_ok=True
            if vn!="m158" and np.isfinite(mdiff): sign_ok=(np.sign(mdiff)==np.sign(obs))
            claim=bool(p<0.05/9 and np.isfinite(rp) and rp<0.05 and sign_ok)
        _vq=vals[invoid&fin]; _cq=vals[ctrl&fin]
        q=np.quantile(_vq,[0.25,0.75]) if len(_vq) else np.array([np.nan,np.nan])
        qc=np.quantile(_cq,[0.25,0.75]) if len(_cq) else np.array([np.nan,np.nan])
        stats_rows.append(dict(prog=prog,variable=vn,primary=primary,strata=mode,
            n_void=int((invoid&fin).sum()),n_ctrl=int((ctrl&fin).sum()),
            median_void=float(np.median(vals[invoid&fin])),median_ctrl=float(np.median(vals[ctrl&fin])),
            median_diff=float(obs),matched_median_diff=float(mdiff) if np.isfinite(mdiff) else np.nan,
            n_matched_pairs=int(npairs),ks_stat=float(ks.statistic),ks_p_descriptive=float(ks.pvalue),
            q25_diff=float(q[0]-qc[0]),q75_diff=float(q[1]-qc[1]),
            perm_sd=float(sd),perm_p=float(p),perm_median=float(pmed),detect95=float(1.96*sd),
            random_p=rp,random_trial_median=rand_summary[vn]["median"] if primary else np.nan,
            random_trial_sd=rand_summary[vn]["sd"] if primary else np.nan,
            random_q025=rand_summary[vn]["q025"] if primary else np.nan,
            random_q975=rand_summary[vn]["q975"] if primary else np.nan,
            claim_pass=claim))
        match_rows.append(dict(prog=prog,variable=vn,n_void_searched=int(invoid.sum()),n_ctrl_searched=int(ctrl.sum()),
            n_void_finite=int((invoid&fin).sum()),n_ctrl_finite=int((ctrl&fin).sum()),
            finite_frac_void=float((invoid&fin).sum()/max(invoid.sum(),1)),
            finite_frac_ctrl=float((ctrl&fin).sum()/max(ctrl.sum(),1)),n_matched_pairs=int(npairs)))
        print(prog,vn,"diff=%.4f perm_p=%.4f rand_p=%s claim=%s"%(obs,p,rp,claim),flush=True)
    # --- planted recovery (1062 only, frozen) ---
    if prog=="1062":
        for vn,shift in (("C1",0.30),("log10r50",-0.20)):
            vals0=vardefs[vn][0].copy(); fin=np.isfinite(vals0)
            universe=np.where(ctrl&fin)[0]
            kv=int((invoid&fin).sum())
            fake=rng.choice(universe,size=kv,replace=False)
            vals=vals0.copy(); vals[fake]=vals[fake]+shift
            fmask=np.zeros(len(df),bool); fmask[fake]=True
            codes_all=strata_codes(df,"full")
            idx=np.where(ctrl&fin)[0]
            obs,p,sd,pmed,_=perm_test(vals[idx],fmask[idx],codes_all[idx],rng)
            planted_rows.append(dict(prog=prog,variable=vn,planted_shift=shift,recovered_diff=float(obs),
                perm_p=float(p),perm_sd=float(sd),n_fake=int(kv),
                pass_recovery=bool(abs(obs-shift)<=0.05 and p<=0.05/9)))
            print("PLANTED",vn,planted_rows[-1],flush=True)

pd.DataFrame(stats_rows).to_csv("work/muse_voidgal/stats.csv",index=False)
pd.DataFrame(rand_rows).to_csv("work/muse_voidgal/random_aperture_stats.csv",index=False)
pd.DataFrame(rand_trial_rows).to_csv("work/muse_voidgal/random_trials.csv",index=False)
pd.DataFrame(rot_rows).to_csv("work/muse_voidgal/rotated_stats.csv",index=False)
pd.DataFrame(match_rows).to_csv("work/muse_voidgal/matched_counts.csv",index=False)
pd.DataFrame(recon_rows).to_csv("work/muse_voidgal/reconciliation.csv",index=False)
pd.DataFrame(planted_rows).to_csv("work/muse_voidgal/planted.csv",index=False)
print("DONE 02")
