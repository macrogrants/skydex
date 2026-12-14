import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import RR, AP02, AP04
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1007/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ_exp":str,"succ_filt":str,"pred_exp":str,"pred_filt":str})
T["tid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
print("loaded",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()),flush=True)
def aparr(mask): return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04); kron=T["kron"].to_numpy(float)
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid,tids=np.arange(N))
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
def group_maps(idx):
    cv=valid[idx,0]; c=stamps[idx,0][cv] if cv.any() else np.empty((0,41,41),np.float32)
    parts=[]; nparts=[]
    for si in (1,2):
        m=valid[idx,si]; parts.append(stamps[idx,si][m]); nparts.append(stamps[idx,si][m]/kron[idx][m,None,None])
    ctrl=np.concatenate(parts,axis=0) if parts and sum(len(p) for p in parts) else np.empty((0,41,41),np.float32)
    ctrln=np.concatenate(nparts,axis=0) if nparts and sum(len(p) for p in nparts) else np.empty((0,41,41),np.float32)
    cn=c/kron[idx][cv,None,None] if len(c) else c
    with np.errstate(all="ignore"):
        cm=np.nanmean(c,axis=0) if len(c) else np.full((41,41),np.nan)
        km=np.nanmean(ctrl,axis=0) if len(ctrl) else np.full((41,41),np.nan)
        cnm=np.nanmean(cn,axis=0) if len(cn) else np.full((41,41),np.nan)
        knm=np.nanmean(ctrln,axis=0) if len(ctrln) else np.full((41,41),np.nan)
        cmed=np.nanmedian(c,axis=0) if len(c) else np.full((41,41),np.nan)
        kmed=np.nanmedian(ctrl,axis=0) if len(ctrl) else np.full((41,41),np.nan)
    return dict(centre_raw=cm,ctrl_raw=km,signal_raw=cm-km,centre_norm=cnm,ctrl_norm=knm,signal_norm=cnm-knm,
                signal_median=cmed-kmed)
def boot_sigma(idx,arr,seed):
    rng=np.random.default_rng(seed); n=len(idx); out=[]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        m=valid[sel,0]; cc=np.mean(arr[sel[m],0]) if m.any() else np.nan
        kk=np.concatenate([arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
        out.append(cc-(np.mean(kk) if len(kk) else np.nan))
    return float(np.nanstd(np.array(out)))
def ap(mp,mask): return float(np.nansum(mp[mask])) if mp is not None else np.nan
An02=A02/kron[:,None]
rows=[]; radrows=[]; maps={}
def process(level,label,batch,smp,idx,lag):
    idx=np.asarray(idx)
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()); nctrl=int(valid[idx,1:].sum()); measured=bool(nc>=15)
    a02r=ap(gm["signal_raw"],AP02); a04r=ap(gm["signal_raw"],AP04); a02c=ap(gm["ctrl_raw"],AP02)
    a02n=ap(gm["signal_norm"],AP02); a04n=ap(gm["signal_norm"],AP04); a02cn=ap(gm["ctrl_norm"],AP02)
    a02med=ap(gm["signal_median"],AP02); a04med=ap(gm["signal_median"],AP04)
    peak=float(np.nanmax(gm["signal_raw"][RR<=2])) if nc else np.nan
    raw_centre_med=np.nan
    paired=np.array([])
    cmask=valid[idx,0]
    if cmask.any():
        ii=idx[cmask]
        raw_centre_med=float(np.median(A02[ii,0]))
        pv=[]
        for t in ii:
            cc=[A02[t,s] for s in (1,2) if valid[t,s]]
            if cc: pv.append(A02[t,0]-np.mean(cc))
        paired=np.array(pv)
    if measured and len(idx)>=15:
        s02=boot_sigma(idx,A02,20261214+len(idx)); s04=boot_sigma(idx,A04,20261214+len(idx)+7); s02n=boot_sigma(idx,An02,20261214+len(idx)+13)
    else:
        s02=s04=s02n=np.nan
    det_core=bool(measured and np.isfinite(s02) and a02r>0 and a02r>3*s02 and abs(a02c)<=3*s02 and a02med>0 and len(paired) and np.median(paired)>0)
    row=dict(lag=int(lag),level=level,group=label,batch=batch,sample=smp,n_target=int(len(idx)),n_centre_valid=nc,n_ctrl_stamps=nctrl,
        measured=measured,detected_core=det_core,
        ab_median=float(np.median(T["ab"].iloc[idx])) if len(idx) else np.nan,
        frac_ab16_17=float(np.mean((T["ab"].iloc[idx]>=16)&(T["ab"].iloc[idx]<17))) if len(idx) else np.nan,
        median_kron=float(np.median(kron[idx])) if len(idx) else np.nan,
        A02_raw_nJy=a02r,A02_raw_sigma=s02,A04_raw_nJy=a04r,A04_raw_sigma=s04,peak_nJy_pix=peak,A02_ctrl_raw_nJy=a02c,
        A02_norm_frac=a02n,A02_norm_sigma=s02n,A04_norm_frac=a04n,A02_ctrl_norm_frac=a02cn,
        A02_median_stack_nJy=a02med,A04_median_stack_nJy=a04med,
        paired_median_A02_nJy=float(np.median(paired)) if len(paired) else np.nan,paired_n=int(len(paired)),
        raw_centre_median_A02_nJy=raw_centre_med)
    rows.append(row)
    for lo,hi in RADIAL:
        m=(RR>=lo)&(RR<hi)
        radrows.append(dict(lag=int(lag),level=level,group=label,batch=batch,sample=smp,rlo=lo,rhi=hi,
            signal_raw=float(np.nanmean(gm["signal_raw"][m])),ctrl_raw=float(np.nanmean(gm["ctrl_raw"][m])),centre_raw=float(np.nanmean(gm["centre_raw"][m])),
            signal_median=float(np.nanmean(gm["signal_median"][m]))))
    key="lag%d|%s|%s|%s|%s"%(int(lag),batch,level,label,smp)
    maps[key+"|signal_raw"]=gm["signal_raw"].astype(np.float32); maps[key+"|signal_norm"]=gm["signal_norm"].astype(np.float32)
    maps[key+"|ctrl_raw"]=gm["ctrl_raw"].astype(np.float32); maps[key+"|signal_median"]=gm["signal_median"].astype(np.float32)
    maps[key+"|centre_raw"]=gm["centre_raw"].astype(np.float32)
    return row
for (lag,batch,smp),g in T.groupby(["lag","batch","mapsample"]):
    process("overall","all",batch,smp,g.index.to_numpy(),lag)
for (lag,batch,smp),g in T.groupby(["lag","batch","mapsample"]):
    for det,gg in g.groupby("det"): process("det_pooled","wfi%02d"%int(det),batch,smp,gg.index.to_numpy(),lag)
    for filt,gg in g.groupby("succ_filt"): process("filt_pooled",str(filt),batch,smp,gg.index.to_numpy(),lag)
    for q,gg in g.groupby("quad_id"): process("seq_pooled",str(q),batch,smp,gg.index.to_numpy(),lag)
    for (filt,det),gg in g.groupby(["succ_filt","det"]): process("filt_det","%s_wfi%02d"%(filt,int(det)),batch,smp,gg.index.to_numpy(),lag)
for lag in (2,3):
  for smp in ("primary","bright"):
    g=T[(T.lag==lag)&(T.batch=="A")&(T.mapsample==smp)]
    process("crowd","symclean","A",smp,g[g.symclean3.astype(bool)].index.to_numpy(),lag)
    process("crowd","not_symclean","A",smp,g[~g.symclean3.astype(bool)].index.to_numpy(),lag)
    med=float(g.succ_dens16.median())
    process("crowd","dens16_le_med","A",smp,g[g.succ_dens16<=med].index.to_numpy(),lag)
    process("crowd","dens16_gt_med","A",smp,g[g.succ_dens16>med].index.to_numpy(),lag)
    process("crowd","predneigh0","A",smp,g[g.pred_nneigh12==0].index.to_numpy(),lag)
    process("crowd","predneigh_ge1","A",smp,g[g.pred_nneigh12>=1].index.to_numpy(),lag)
    process("crowd","succdist_le3","A",smp,g[g.succ_dist_centre<=3].index.to_numpy(),lag)
    process("crowd","succdist_3_5","A",smp,g[(g.succ_dist_centre>3)&(g.succ_dist_centre<=5)].index.to_numpy(),lag)
    process("crowd","succdist_gt5","A",smp,g[g.succ_dist_centre>5].index.to_numpy(),lag)
R=pd.DataFrame(rows)
# pooled overall crowding gate for primary/bright
sym={ (r["sample"]):r.A02_raw_nJy for r in R[(R.level=="crowd")&(R.group=="symclean")].itertuples(index=False) } if False else {}
crowd=R[(R.level=="crowd")&(R.group=="symclean")]
symmap={}
for _,r in crowd.iterrows(): symmap[(int(r.lag),r["sample"])]=r["A02_raw_nJy"]
det=[]
for _,r in R.iterrows():
    d=bool(r.detected_core)
    if r.level=="overall" and r["batch"]=="A" and r["sample"] in ("primary","bright"):
        d=bool(d and np.isfinite(symmap.get((int(r.lag),r["sample"]),np.nan)) and symmap[(int(r.lag),r["sample"])]>0)
    det.append(d)
R["detected"]=det
R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["lag","batch","level","sample","measured","detected"]).size().to_string())
print(R[R.level=="overall"]["lag"].to_string() if False else R[R.level=="overall"][["batch","sample","n_target","n_centre_valid","measured","detected","detected_core","A02_raw_nJy","A02_raw_sigma","A02_median_stack_nJy","paired_median_A02_nJy","A02_ctrl_raw_nJy","A02_norm_frac"]].to_string())
summ=dict(n_targets=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()),groups_defined=int(len(R)),
  n_images=int(T.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0]))
for (lag,batch,smp),g in R[R.level=="overall"].groupby(["lag","batch","sample"]):
    q=g.iloc[0]
    summ["lag%d_%s_%s"%(int(lag),batch,smp)]=dict(A02_raw=float(q.A02_raw_nJy),sigma=float(q.A02_raw_sigma),A02_norm=float(q.A02_norm_frac),n=int(q.n_centre_valid),detected=bool(q.detected),
        A02_median=float(q.A02_median_stack_nJy),paired=float(q.paired_median_A02_nJy),ctrl=float(q.A02_ctrl_raw_nJy),measured=bool(q.measured))
json.dump(summ,open(W+"summary.json","w"),indent=1)
print(json.dumps(summ,indent=1))
