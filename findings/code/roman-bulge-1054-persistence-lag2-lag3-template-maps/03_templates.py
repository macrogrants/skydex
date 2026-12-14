import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsbulge/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"succ_exp":str,"succ_filt":str,"lag":int}); T["tid"]=np.arange(len(T))
N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()),flush=True)
sys.path.insert(0,"the project root/code/muse_lag2mapsbulge")
from stamps_lib import RR, AP02, AP04
def aparr(mask): return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04); kron=T["kron"].to_numpy(float)
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid,lag=T["lag"].to_numpy(int))
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
def group_maps(idx):
    out={}
    for kind,norm in (("raw",False),("norm",True)):
        cs=[]; ks=[]
        for si in (0,1,2):
            m=valid[idx,si]
            if m.any():
                a=stamps[idx[m],si]
                if norm: a=a/kron[idx[m],None,None]
                (cs if si==0 else ks).append(a)
        c=np.concatenate(cs,axis=0) if cs else np.empty((0,41,41),np.float32)
        kk=np.concatenate(ks,axis=0) if ks else np.empty((0,41,41),np.float32)
        with np.errstate(all="ignore"):
            cm=np.nanmean(c,axis=0) if len(c) else np.full((41,41),np.nan)
            km=np.nanmean(kk,axis=0) if len(kk) else np.full((41,41),np.nan)
            cmd=np.nanmedian(c,axis=0) if len(c) else np.full((41,41),np.nan)
            kmd=np.nanmedian(kk,axis=0) if len(kk) else np.full((41,41),np.nan)
        out[kind]=dict(centre_mean=cm,ctrl_mean=km,signal_mean=cm-km,centre_med=cmd,ctrl_med=kmd,signal_med=cmd-kmd)
    return out
def boot(idx,seed):
    rng=np.random.default_rng(seed); n=len(idx); out=[]
    An02=A02/kron[:,None]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        def sig(arr):
            m=valid[sel,0]; cc=np.mean(arr[sel[m],0]) if m.any() else np.nan
            parts=[arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]
            kk=np.concatenate(parts) if parts else np.array([])
            return cc-(np.mean(kk) if len(kk) else np.nan)
        out.append([sig(A02),sig(A04),sig(An02)])
    return np.nanstd(np.array(out),axis=0)
rows=[]; radrows=[]; maps={}
symclean_overall={}
def process(level,label,idx,sample_override=None,lag=None):
    idx=np.asarray(idx,int)
    smp=sample_override or (str(T["mapsample"].iloc[idx[0]]) if len(idx) else "?")
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()); nctrl=int(valid[idx,1:].sum())
    measured=nc>=15
    def ap(mp,mask): return float(np.nansum(mp[mask])) if mp is not None and np.isfinite(mp).any() else np.nan
    sr=gm["raw"]["signal_mean"]; sm=gm["raw"]["signal_med"]; sn=gm["norm"]["signal_mean"]
    a02r=ap(sr,AP02); a04r=ap(sr,AP04); a02m=ap(sm,AP02); a04m=ap(sm,AP04); a02n=ap(sn,AP02)
    ctrl02=ap(gm["raw"]["ctrl_mean"],AP02)
    peak=float(np.nanmax(sr[RR<=2])) if nc and np.isfinite(sr[RR<=2]).any() else np.nan
    peakm=float(np.nanmax(sm[RR<=2])) if nc and np.isfinite(sm[RR<=2]).any() else np.nan
    pdiff=[]
    for i in idx:
        if valid[i,0] and valid[i,1:].any():
            pdiff.append(A02[i,0]-np.mean(A02[i,1:][valid[i,1:]]))
    paired_med=float(np.median(pdiff)) if pdiff else np.nan
    centre_med02=float(np.median(A02[idx[valid[idx,0]],0])) if nc else np.nan
    if measured and len(idx)>=15:
        bs=boot(idx,20261214+len(idx)); s02=float(bs[0]); s04=float(bs[1]); s02n=float(bs[2])
    else:
        s02=s04=s02n=np.nan
    det=bool(measured and np.isfinite(s02) and s02>0 and a02r>0 and a02r>3*s02 and abs(ctrl02)<=3*s02 and a02m>0 and paired_med>0)
    if level=="overall" and (lag,smp) in symclean_overall:
        det=bool(det and symclean_overall[(lag,smp)]>0)
    row=dict(level=level,lag=int(lag),group=label,sample=smp,n_target=int(len(idx)),n_centre_valid=nc,n_ctrl_stamps=nctrl,
        measured=bool(measured),detected=det,
        ab_median=float(np.median(T["ab"].iloc[idx])) if len(idx) else np.nan,
        median_kron=float(np.median(kron[idx])) if len(idx) else np.nan,
        A02_mean_nJy=a02r,A02_mean_sigma=s02,A04_mean_nJy=a04r,A04_mean_sigma=s04,
        A02_med_nJy=a02m,A04_med_nJy=a04m,peak_mean=peak,peak_med=peakm,
        A02_ctrl_nJy=ctrl02,A02_norm_frac=a02n,A02_norm_sigma=s02n,
        paired_med_A02_nJy=paired_med,centre_med_A02_nJy=centre_med02)
    rows.append(row)
    for lo,hi in RADIAL:
        m=(RR>=lo)&(RR<hi)
        radrows.append(dict(level=level,lag=int(lag),group=label,sample=smp,rlo=lo,rhi=hi,
            signal_mean=float(np.nanmean(sr[m])) if np.isfinite(sr[m]).any() else np.nan,
            signal_med=float(np.nanmean(sm[m])) if np.isfinite(sm[m]).any() else np.nan,
            ctrl_mean=float(np.nanmean(gm["raw"]["ctrl_mean"][m])) if np.isfinite(gm["raw"]["ctrl_mean"][m]).any() else np.nan,
            centre_mean=float(np.nanmean(gm["raw"]["centre_mean"][m])) if np.isfinite(gm["raw"]["centre_mean"][m]).any() else np.nan))
    key="lag%d|%s|%s|%s"%(int(lag),level,label,smp)
    maps[key+"|signal_mean"]=sr.astype(np.float32); maps[key+"|signal_med"]=sm.astype(np.float32)
    maps[key+"|signal_norm"]=sn.astype(np.float32); maps[key+"|ctrl_mean"]=gm["raw"]["ctrl_mean"].astype(np.float32)
    return row
med_dens_by_lag={}
for LAG in (2,3):
    TL=T[T.lag==LAG]
    P=TL[TL.mapsample=="primary"]; B=TL[TL.mapsample=="bright"]
    med_dens=float(np.median(P["succ_dens16"])); med_dens_by_lag[LAG]=med_dens
    splits=[
     ("symclean3", P[P.symclean3.astype(bool)].index.to_numpy()),
     ("not_symclean3", P[~P.symclean3.astype(bool)].index.to_numpy()),
     ("dens16_le_med", P[P.succ_dens16<=med_dens].index.to_numpy()),
     ("dens16_gt_med", P[P.succ_dens16>med_dens].index.to_numpy()),
     ("predneigh12_0", P[P.pred_nneigh12==0].index.to_numpy()),
     ("predneigh12_ge1", P[P.pred_nneigh12>=1].index.to_numpy()),
     ("succdist_le3", P[P.succ_dist_centre<=3].index.to_numpy()),
     ("succdist_3_5", P[(P.succ_dist_centre>3)&(P.succ_dist_centre<=5)].index.to_numpy()),
     ("succdist_gt5", P[P.succ_dist_centre>5].index.to_numpy()),
    ]
    crowdrows=[]
    for lab,idx in splits:
        crowdrows.append(process("crowd_primary",lab,idx,sample_override="primary",lag=LAG))
    for lab,idx in [("symclean3",B[B.symclean3.astype(bool)].index.to_numpy()),("not_symclean3",B[~B.symclean3.astype(bool)].index.to_numpy())]:
        crowdrows.append(process("crowd_bright",lab,idx,sample_override="bright",lag=LAG))
    for r in crowdrows:
        if r["level"]=="crowd_primary" and r["group"]=="symclean3": symclean_overall[(LAG,"primary")]=r["A02_mean_nJy"]
        if r["level"]=="crowd_bright" and r["group"]=="symclean3": symclean_overall[(LAG,"bright")]=r["A02_mean_nJy"]
for LAG in (2,3):
    TL=T[T.lag==LAG]
    for smp,g in TL.groupby("mapsample"):
        process("overall","all_bulge1054",g.index.to_numpy(),lag=LAG)
    for (det,smp),g in TL.groupby(["det","mapsample"]):
        process("det_pooled","wfi%02d"%int(det),g.index.to_numpy(),lag=LAG)
    for (filt,smp),g in TL.groupby(["filt","mapsample"]):
        process("filt_pooled",str(filt),g.index.to_numpy(),lag=LAG)
    for (seq,smp),g in TL.groupby(["quad_id","mapsample"]):
        process("seq_pooled",str(seq),g.index.to_numpy(),lag=LAG)
    for (filt,det,smp),g in TL.groupby(["filt","det","mapsample"]):
        process("filt_det","%s_wfi%02d"%(filt,int(det)),g.index.to_numpy(),lag=LAG)
R=pd.DataFrame(rows); R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["lag","level","sample","measured","detected"]).size().to_string())
cols=["lag","level","group","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy"]
for lev in ("overall","crowd_primary","crowd_bright"):
    print(R[R.level==lev][cols].to_string())
summ=dict(n_targets=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  med_dens16_primary_lag2=med_dens_by_lag[2],med_dens16_primary_lag3=med_dens_by_lag[3],
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()),by_lag={})
for LAG in (2,3):
    d=dict(n_targets=int((T.lag==LAG).sum()),n_centre_valid=int(valid[(T.lag==LAG).to_numpy(),0].sum()))
    for smp in ("primary","bright","nullpop"):
        q=R[(R.level=="overall")&(R["sample"]==smp)&(R.lag==LAG)]
        if len(q):
            q=q.iloc[0]
            d[smp]=dict(A02_mean=float(q.A02_mean_nJy),sigma=float(q.A02_mean_sigma),A04_mean=float(q.A04_mean_nJy),A04_sigma=float(q.A04_mean_sigma),
                A02_med=float(q.A02_med_nJy),A04_med=float(q.A04_med_nJy),paired_med=float(q.paired_med_A02_nJy),
                centre_med=float(q.centre_med_A02_nJy),ctrl=float(q.A02_ctrl_nJy),norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),
                peak_mean=float(q.peak_mean),peak_med=float(q.peak_med),detected=bool(q.detected),n=int(q.n_centre_valid),ntarget=int(q.n_target))
    summ["by_lag"]["lag%d"%LAG]=d
LAG1=pd.read_csv("the project root/work/muse_bulgepersistencemap/templates_table.csv")
decay={}
try:
    P1=pd.read_csv("the project root/work/muse_bulgepersistencemap/targets_all.csv",dtype={"succ1_exp":str})
    z1=np.load("the project root/work/muse_bulgepersistencemap/aperture_scalars.npz")
    A1=z1["A02"]; V1=z1["valid"]
    paired1=np.full(len(P1),np.nan)
    for i in range(len(P1)):
        if V1[i,0] and V1[i,1:].any(): paired1[i]=A1[i,0]-np.mean(A1[i,1:][V1[i,1:]])
    key1={}
    for i,r in enumerate(P1.itertuples()):
        key1[(str(r.quad_id),int(r.det),round(float(r.x),4),round(float(r.y),4))]=paired1[i]
    pairedL=np.full(N,np.nan)
    for i in range(N):
        if valid[i,0] and valid[i,1:].any(): pairedL[i]=A02[i,0]-np.mean(A02[i,1:][valid[i,1:]])
    for LAG in (2,3):
        decay["lag%d"%LAG]={}
        for smp in ("primary","bright","nullpop"):
            q0=LAG1[(LAG1.level=="overall")&(LAG1["sample"]==smp)]
            qL=R[(R.level=="overall")&(R["sample"]==smp)&(R.lag==LAG)]
            d=dict()
            if len(q0) and len(qL):
                q0=q0.iloc[0]; qL=qL.iloc[0]
                d=dict(lag1_median_A02=float(q0.A02_med_nJy),lag1_median_sigma=float(q0.A02_mean_sigma),
                       lag1_mean_A02=float(q0.A02_mean_nJy),lag1_mean_sigma=float(q0.A02_mean_sigma),
                       lagL_median_A02=float(qL.A02_med_nJy),lagL_mean_A02=float(qL.A02_mean_nJy),
                       ratio_of_medians=(float(qL.A02_med_nJy)/float(q0.A02_med_nJy) if float(q0.A02_med_nJy)!=0 else np.nan),
                       ratio_of_means=(float(qL.A02_mean_nJy)/float(q0.A02_mean_nJy) if float(q0.A02_mean_nJy)!=0 else np.nan))
            pairs=[]
            for i in range(N):
                if int(T["lag"].iloc[i])==LAG and str(T["mapsample"].iloc[i])==smp:
                    k=(str(T["quad_id"].iloc[i]),int(T["det"].iloc[i]),round(float(T["x"].iloc[i]),4),round(float(T["y"].iloc[i]),4))
                    if k in key1 and np.isfinite(key1[k]) and np.isfinite(pairedL[i]): pairs.append((key1[k],pairedL[i]))
            d["paired_intersection_n"]=len(pairs)
            if pairs:
                arr=np.array(pairs); d["paired_median_lagL_on_intersection"]=float(np.median(arr[:,1]))
                m=arr[:,0]>30.0; d["paired_gt30_n"]=int(m.sum())
                d["paired_ratio_median_gt30"]=(float(np.median(arr[m,1]/arr[m,0])) if int(m.sum())>=15 else None)
                d["paired_median_lagL_on_gt30"]=(float(np.median(arr[m,1])) if int(m.sum())>=15 else None)
                d["paired_median_lag1_on_gt30"]=(float(np.median(arr[m,0])) if int(m.sum())>=15 else None)
            decay["lag%d"%LAG][smp]=d
except Exception as e:
    decay["error"]=repr(e)[:300]
summ["decay"]=decay
json.dump(summ,open(W+"summary.json","w"),indent=1)
print(json.dumps(summ,indent=1))
