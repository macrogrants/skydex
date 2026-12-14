import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import RR, AP02, AP04
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True); T["rid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); rids=z["rids"]; stamps[rids]=z["stamps"]; valid[rids]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()),flush=True)
def aparr(mask): return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04); kron=T["kron"].to_numpy(float)
An02=A02/kron[:,None]; An04=A04/kron[:,None]
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid,tids=T["tid"].to_numpy())
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
def boot_sig(idx,arr,seed):
    rng=np.random.default_rng(seed); n=len(idx); out=[]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        m=valid[sel,0]; cc=np.mean(arr[sel[m],0]) if m.any() else np.nan
        kk=np.concatenate([arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
        out.append(cc-(np.mean(kk) if len(kk) else np.nan))
    return float(np.nanstd(np.array(out)))
def group_maps(idx):
    c=stamps[idx,0][valid[idx,0]] if (valid[idx,0]).any() else np.empty((0,41,41),np.float32)
    ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0) if len(idx) else np.empty((0,41,41),np.float32)
    cn=c/kron[idx][valid[idx,0],None,None] if len(c) else c
    ctrln=np.concatenate([(stamps[idx,1][valid[idx,1]]/kron[idx][valid[idx,1],None,None]) if valid[idx,1].any() else np.empty((0,41,41),np.float32),
                          (stamps[idx,2][valid[idx,2]]/kron[idx][valid[idx,2],None,None]) if valid[idx,2].any() else np.empty((0,41,41),np.float32)],axis=0) if len(idx) else np.empty((0,41,41),np.float32)
    with np.errstate(all="ignore"):
        cm=np.nanmean(c,axis=0) if len(c) else np.full((41,41),np.nan)
        km=np.nanmean(ctrl,axis=0) if len(ctrl) else np.full((41,41),np.nan)
        cnm=np.nanmean(cn,axis=0) if len(cn) else np.full((41,41),np.nan)
        knm=np.nanmean(ctrln,axis=0) if len(ctrln) else np.full((41,41),np.nan)
    return dict(centre_raw=cm,ctrl_raw=km,signal_raw=cm-km,centre_norm=cnm,ctrl_norm=knm,signal_norm=cnm-knm)
rows=[]; radrows=[]; maps={}
def process(lag,level,label,idx,smp):
    idx=np.asarray(idx); gm=group_maps(idx)
    nc=int(valid[idx,0].sum()) if len(idx) else 0; nctrl=int(valid[idx,1:].sum()) if len(idx) else 0
    measured=nc>=15
    def ap(mp,mask): return float(np.nansum(mp[mask]))
    a02r=ap(gm["signal_raw"],AP02); a04r=ap(gm["signal_raw"],AP04); a02c=ap(gm["ctrl_raw"],AP02)
    a02n=ap(gm["signal_norm"],AP02); a04n=ap(gm["signal_norm"],AP04); a02cn=ap(gm["ctrl_norm"],AP02)
    peak=float(np.nanmax(gm["signal_raw"][RR<=2])) if nc else np.nan
    if measured and len(idx)>=15:
        seed=20261214+len(idx)
        s02=boot_sig(idx,A02,seed); s04=boot_sig(idx,A04,seed+1); s02n=boot_sig(idx,An02,seed+2)
    else:
        s02=s04=s02n=np.nan
    det=bool(measured and np.isfinite(s02) and a02r>3*s02 and abs(a02c)<=3*s02)
    rows.append(dict(lag=int(lag),level=level,group=label,sample=smp,n_target=int(len(idx)),n_centre_valid=nc,n_ctrl_stamps=nctrl,
        measured=bool(measured),detected=det,
        ab_median=float(np.median(T["ab"].iloc[idx])) if len(idx) else np.nan,
        frac_ab16_17=float(np.mean((T["ab"].iloc[idx]>=16)&(T["ab"].iloc[idx]<17))) if len(idx) else np.nan,
        median_kron=float(np.median(kron[idx])) if len(idx) else np.nan,
        A02_raw_nJy=a02r,A02_raw_sigma=s02,A04_raw_nJy=a04r,A04_raw_sigma=s04,peak_nJy_pix=peak,A02_ctrl_raw_nJy=a02c,
        A02_norm_frac=a02n,A02_norm_sigma=s02n,A04_norm_frac=a04n,A02_ctrl_norm_frac=a02cn))
    for lo,hi in RADIAL:
        m=(RR>=lo)&(RR<hi)
        radrows.append(dict(lag=int(lag),level=level,group=label,sample=smp,rlo=lo,rhi=hi,
            signal_raw=float(np.nanmean(gm["signal_raw"][m])),ctrl_raw=float(np.nanmean(gm["ctrl_raw"][m])),centre_raw=float(np.nanmean(gm["centre_raw"][m]))))
    key="lag%d|%s|%s|%s"%(lag,level,label,smp)
    maps[key+"|signal_raw"]=gm["signal_raw"].astype(np.float32); maps[key+"|signal_norm"]=gm["signal_norm"].astype(np.float32); maps[key+"|ctrl_raw"]=gm["ctrl_raw"].astype(np.float32)
for lag in (2,3):
    Tl=T[T.lag==lag]
    for smp,g in Tl.groupby("sample"):
        process(lag,"overall","all_%s"%smp,g.index.to_numpy(),str(smp))
    for (filt,smp),g in Tl.groupby(["filt","sample"]):
        process(lag,"filt_pooled",str(filt),g.index.to_numpy(),str(smp))
    for (det,smp),g in Tl.groupby(["det","sample"]):
        process(lag,"det_pooled","wfi%02d"%det,g.index.to_numpy(),str(smp))
    for (filt,det,smp),g in Tl.groupby(["filt","det","sample"]):
        process(lag,"filt_det","%s_wfi%02d"%(filt,det),g.index.to_numpy(),str(smp))
    P=Tl[Tl["sample"]=="primary"]
    process(lag,"ab_slice","primary_ab16_17",P[(P.ab>=16)&(P.ab<17)].index.to_numpy(),"primary_ab16_17")
    process(lag,"ab_slice","primary_ab17_18",P[(P.ab>=17)&(P.ab<18)].index.to_numpy(),"primary_ab17_18")
    B=Tl[Tl["sample"]=="bright"]
    process(lag,"ab_slice","bright_ab_lt15",B[B.ab<15].index.to_numpy(),"bright_ab_lt15")
    process(lag,"ab_slice","bright_ab15_16",B[(B.ab>=15)&(B.ab<16)].index.to_numpy(),"bright_ab15_16")
    Nn=Tl[Tl["sample"]=="nullpop"]
    process(lag,"ab_slice","nullpop_ab19_20",Nn[(Nn.ab>=19)&(Nn.ab<20)].index.to_numpy(),"nullpop_ab19_20")
    process(lag,"ab_slice","nullpop_ab20_21",Nn[(Nn.ab>=20)&(Nn.ab<21)].index.to_numpy(),"nullpop_ab20_21")
R=pd.DataFrame(rows); R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["lag","level","sample","measured","detected"]).size().to_string())
cols=["group","sample","n_target","n_centre_valid","measured","detected","A02_raw_nJy","A02_raw_sigma","A02_norm_frac","A02_norm_sigma","A02_ctrl_raw_nJy"]
for lag in (2,3):
    print("lag",lag,"overall:"); print(R[(R.lag==lag)&(R.level=="overall")][cols].to_string())
    print("lag",lag,"filt_pooled primary:"); print(R[(R.lag==lag)&(R.level=="filt_pooled")&(R["sample"]=="primary")][cols].to_string())
summ=dict(n_rows=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()),n_groups=int(len(R)))
for lag in (2,3):
    for smp in ("primary","bright","nullpop"):
        q=R[(R.lag==lag)&(R.level=="overall")&(R["sample"]==smp)]
        if len(q):
            q=q.iloc[0]
            summ["lag%d_%s"%(lag,smp)]=dict(A02_raw=float(q.A02_raw_nJy),sigma=float(q.A02_raw_sigma),A02_norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),n=int(q.n_centre_valid),measured=bool(q.measured),detected=bool(q.detected))
json.dump(summ,open(W+"summary.json","w"),indent=1)
print(json.dumps(summ,indent=1))
