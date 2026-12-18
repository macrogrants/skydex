import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
ROOT="the project root"; W=ROOT+"/work/muse_bulgepersistencemap/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ1_exp":str,"succ1_filt":str}); T["tid"]=np.arange(len(T))
N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()))
from stamps_lib import RR, AP02, AP04
sys.path.insert(0,"the project root/code/muse_bulgepersistencemap")
def aparr(mask): return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04); kron=T["kron"].to_numpy(float)
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid)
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
    An02=A02/kron[:,None]; An04=A04/kron[:,None]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        def sig(arr):
            m=valid[sel,0]; cc=np.mean(arr[sel[m],0]) if m.any() else np.nan
            kk=np.concatenate([arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
            return cc-(np.mean(kk) if len(kk) else np.nan)
        out.append([sig(A02),sig(A04),sig(An02)])
    return np.nanstd(np.array(out),axis=0)
rows=[]; radrows=[]; maps={}
symclean_overall={}
def process(level,label,idx,sample_override=None):
    idx=np.asarray(idx,int)
    smp=sample_override or (str(T["samplelabel"].iloc[idx[0]]) if len(idx) else "?")
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()); nctrl=int(valid[idx,1:].sum())
    measured=nc>=15
    def ap(mp,mask): return float(np.nansum(mp[mask])) if mp is not None and np.isfinite(mp).any() else np.nan
    sr=gm["raw"]["signal_mean"]; sm=gm["raw"]["signal_med"]; sn=gm["norm"]["signal_mean"]
    a02r=ap(sr,AP02); a04r=ap(sr,AP04); a02m=ap(sm,AP02); a04m=ap(sm,AP04); a02n=ap(sn,AP02)
    ctrl02=ap(gm["raw"]["ctrl_mean"],AP02)
    peak=float(np.nanmax(sr[RR<=2])) if nc and np.isfinite(sr[RR<=2]).any() else np.nan
    peakm=float(np.nanmax(sm[RR<=2])) if nc and np.isfinite(sm[RR<=2]).any() else np.nan
    # paired per-target median A02
    pdiff=[]
    for i in idx:
        if valid[i,0] and valid[i,1:].any():
            pdiff.append(A02[i,0]-np.mean(A02[i,1:][valid[i,1:]]))
    paired_med=float(np.median(pdiff)) if pdiff else np.nan
    centre_med02=float(np.median(A02[idx[valid[idx,0]],0])) if nc else np.nan
    if measured and len(idx)>=15:
        s02,s04,s02n=[float(v) for v in boot(idx,20261214+len(idx))]
    else:
        s02=s04=s02n=np.nan
    det=bool(measured and np.isfinite(s02) and s02>0 and a02r>0 and a02r>3*s02 and abs(ctrl02)<=3*s02 and a02m>0 and paired_med>0)
    if level=="overall" and smp in symclean_overall:
        det=bool(det and symclean_overall[smp]>0)
    row=dict(level=level,group=label,sample=smp,n_target=int(len(idx)),n_centre_valid=nc,n_ctrl_stamps=nctrl,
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
        radrows.append(dict(level=level,group=label,sample=smp,rlo=lo,rhi=hi,
            signal_mean=float(np.nanmean(sr[m])) if np.isfinite(sr[m]).any() else np.nan,
            signal_med=float(np.nanmean(sm[m])) if np.isfinite(sm[m]).any() else np.nan,
            ctrl_mean=float(np.nanmean(gm["raw"]["ctrl_mean"][m])) if np.isfinite(gm["raw"]["ctrl_mean"][m]).any() else np.nan,
            centre_mean=float(np.nanmean(gm["raw"]["centre_mean"][m])) if np.isfinite(gm["raw"]["centre_mean"][m]).any() else np.nan))
    key="%s|%s|%s"%(level,label,smp)
    maps[key+"|signal_mean"]=sr.astype(np.float32); maps[key+"|signal_med"]=sm.astype(np.float32)
    maps[key+"|signal_norm"]=sn.astype(np.float32); maps[key+"|ctrl_mean"]=gm["raw"]["ctrl_mean"].astype(np.float32)
    return row
# crowding splits FIRST (overall detection gate uses symclean sign)
P=T[T.samplelabel=="primary"]; B=T[T.samplelabel=="bright"]
med_dens=float(np.median(P["succ_dens16"]))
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
    crowdrows.append(process("crowd_primary",lab,idx,sample_override="primary"))
for lab,idx in [("symclean3",B[B.symclean3.astype(bool)].index.to_numpy()),("not_symclean3",B[~B.symclean3.astype(bool)].index.to_numpy())]:
    crowdrows.append(process("crowd_bright",lab,idx,sample_override="bright"))
for r in crowdrows:
    if r["level"]=="crowd_primary" and r["group"]=="symclean3": symclean_overall["primary"]=r["A02_mean_nJy"]
    if r["level"]=="crowd_bright" and r["group"]=="symclean3": symclean_overall["bright"]=r["A02_mean_nJy"]
# overall, det, filt, seq, filt_det
for smp,g in T.groupby("samplelabel"):
    process("overall","all_bulge1054",g.index.to_numpy())
for (det,smp),g in T.groupby(["det","samplelabel"]):
    process("det_pooled","wfi%02d"%int(det),g.index.to_numpy())
for (filt,smp),g in T.groupby(["filt","samplelabel"]):
    process("filt_pooled",str(filt),g.index.to_numpy())
for (seq,smp),g in T.groupby(["quad_id","samplelabel"]):
    process("seq_pooled",str(seq),g.index.to_numpy())
for (filt,det,smp),g in T.groupby(["filt","det","samplelabel"]):
    process("filt_det","%s_wfi%02d"%(filt,int(det)),g.index.to_numpy())
R=pd.DataFrame(rows); R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["level","sample","measured","detected"]).size().to_string())
cols=["level","group","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy"]
for lev in ("overall","crowd_primary","crowd_bright"):
    print(R[R.level==lev][cols].to_string())
print("det_pooled primary:\n",R[(R.level=="det_pooled")&(R["sample"]=="primary")][cols].to_string())
summ=dict(n_targets=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  med_dens16_primary=med_dens,groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()))
for smp in ("primary","bright","nullpop"):
    q=R[(R.level=="overall")&(R["sample"]==smp)]
    if len(q):
        q=q.iloc[0]
        summ[smp]=dict(A02_mean=float(q.A02_mean_nJy),sigma=float(q.A02_mean_sigma),A04_mean=float(q.A04_mean_nJy),
            A02_med=float(q.A02_med_nJy),A04_med=float(q.A04_med_nJy),paired_med=float(q.paired_med_A02_nJy),
            centre_med=float(q.centre_med_A02_nJy),ctrl=float(q.A02_ctrl_nJy),norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),
            peak_mean=float(q.peak_mean),peak_med=float(q.peak_med),detected=bool(q.detected),n=int(q.n_centre_valid),ntarget=int(q.n_target))
json.dump(summ,open(W+"summary.json","w"),indent=1)
print(json.dumps(summ,indent=1))
