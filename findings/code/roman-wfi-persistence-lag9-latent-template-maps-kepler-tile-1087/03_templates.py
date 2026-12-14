import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import RR, AP02, AP04
LAG=sys.argv[1]
assert LAG in ("9",), LAG
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapskep/"
T=pd.read_csv(W+"targets_lag%s.csv"%LAG,dtype={"prog":str}); T["tid"]=np.arange(len(T))
N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img_lag%s/*.npz"%LAG)):
    z=np.load(fn); tids=z["tids"]; stamps[tids]=z["stamps"]; valid[tids]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()))
# per-stamp aperture scalars (raw nJy)
def aparr(mask):
    return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04)
kron=T["kron"].to_numpy(float)
np.savez(W+"aperture_scalars_lag%s.npz"%LAG,A02=A02,A04=A04,valid=valid)
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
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
def boot(idx,seed):
    rng=np.random.default_rng(seed); n=len(idx); out=[]
    cval=valid[idx,0]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        def sig(arr,vals):
            cc=[]; kk=[]
            m=valid[sel,0]; 
            if m.any(): cc.append(np.mean(arr[sel[m],0]))
            else: cc.append(np.nan)
            for si in (1,2):
                mm=valid[sel,si]
                if mm.any(): kk.append(arr[sel[mm],si])
            kk=np.concatenate(kk) if kk else np.array([])
            return (cc[0] if cc else np.nan)-(np.mean(kk) if len(kk) else np.nan)
        kn=kron[sel]
        # normalised arr per target: build on fly via raw/kron of selected
        out.append([sig(A02,A02),sig(A04,A04)])
    return np.nanstd(np.array(out),axis=0)
rows=[]; radrows=[]; maps={}
def process(level,label,idx,smp_override=None):
    smp=smp_override or (str(T["sample"].iloc[idx[0]]) if len(idx) else "?")
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()); nctrl=int(valid[idx,1:].sum())
    measured = nc>=15
    def ap(mp,mask): return float(np.nansum(mp[mask])) if mp is not None else np.nan
    a02r=ap(gm["signal_raw"],AP02); a04r=ap(gm["signal_raw"],AP04)
    a02c=ap(gm["ctrl_raw"],AP02); a02n=ap(gm["signal_norm"],AP02); a04n=ap(gm["signal_norm"],AP04); a02cn=ap(gm["ctrl_norm"],AP02)
    peak=float(np.nanmax(gm["signal_raw"][RR<=2])) if nc else np.nan
    if measured and len(idx)>=15:
        bs=boot(idx,20261214+len(idx))
        s02,s04=float(bs[0]),float(bs[1])
        # norm bootstrap sigma: scale approx via per-target norm scalars bootstrap
        rng=np.random.default_rng(20261214+len(idx)); bk=[]
        An02=A02/kron[:,None]
        nn=len(idx)
        for b in range(200):
            sel=idx[rng.integers(0,nn,nn)]
            m=valid[sel,0]; cc=np.mean(An02[sel[m],0]) if m.any() else np.nan
            kk=np.concatenate([An02[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
            bk.append(cc-(np.mean(kk) if len(kk) else np.nan))
        s02n=float(np.nanstd(bk))
    else:
        s02=s04=s02n=np.nan
    det = bool(measured and np.isfinite(s02) and a02r>3*s02 and abs(a02c)<=3*s02)
    row=dict(level=level,group=label,sample=smp,n_target=len(idx),n_centre_valid=nc,n_ctrl_stamps=nctrl,
        measured=bool(measured),detected=det,
        ab_median=float(np.median(T["ab"].iloc[idx])) if len(idx) else np.nan,
        frac_ab16_17=float(np.mean((T["ab"].iloc[idx]>=16)&(T["ab"].iloc[idx]<17))) if len(idx) else np.nan,
        median_kron=float(np.median(kron[idx])) if len(idx) else np.nan,
        A02_raw_nJy=a02r,A02_raw_sigma=s02,A04_raw_nJy=a04r,A04_raw_sigma=s04,peak_nJy_pix=peak,A02_ctrl_raw_nJy=a02c,
        A02_norm_frac=a02n,A02_norm_sigma=s02n,A04_norm_frac=a04n,A02_ctrl_norm_frac=a02cn)
    rows.append(row)
    for lo,hi in RADIAL:
        m=(RR>=lo)&(RR<hi)
        radrows.append(dict(level=level,group=label,sample=smp,rlo=lo,rhi=hi,
            signal_raw=float(np.nanmean(gm["signal_raw"][m])),ctrl_raw=float(np.nanmean(gm["ctrl_raw"][m])),centre_raw=float(np.nanmean(gm["centre_raw"][m]))))
    key="%s|%s|%s"%(level,label,smp)
    maps[key+"|signal_raw"]=gm["signal_raw"].astype(np.float32); maps[key+"|signal_norm"]=gm["signal_norm"].astype(np.float32)
    maps[key+"|ctrl_raw"]=gm["ctrl_raw"].astype(np.float32)
    return row
for (det,smp),g in T.groupby(["det","sample"]):
    process("det_pooled","wfi%02d"%det,g.index.to_numpy())
for smp,g in T.groupby("sample"):
    process("overall","all_%s"%smp,g.index.to_numpy(),smp_override=str(smp))
# AB sub-slices (pooled only, same stamps)
P=T[T["sample"]=="primary"]
process("ab_slice","primary_ab15_16",P[P.ab<16].index.to_numpy(),smp_override="primary_ab15_16")
process("ab_slice","primary_ab16_17",P[P.ab>=16].index.to_numpy(),smp_override="primary_ab16_17")
Nn=T[T["sample"]=="nullpop"]
process("ab_slice","nullpop_ab19_20",Nn[Nn.ab<20].index.to_numpy(),smp_override="nullpop_ab19_20")
process("ab_slice","nullpop_ab20_21",Nn[Nn.ab>=20].index.to_numpy(),smp_override="nullpop_ab20_21")
# clean diagnostic (frozen): primary with no succ1-5 intermediate or succ6 direct catalogue flag at the pred pixel
Pcl=P[(~P["contam_mid1"].astype(bool))&(~P["contam_mid2"].astype(bool))&(~P["contam_mid3"].astype(bool))&(~P["contam_mid4"].astype(bool))&(~P["contam_mid5"].astype(bool))&(~P["contam_mid6"].astype(bool))&(~P["contam_mid7"].astype(bool))&(~P["contam_mid8"].astype(bool))&(~P["contam9_direct"].astype(bool))]
process("clean_pooled","primary_clean",Pcl.index.to_numpy(),smp_override="primary_clean")
R=pd.DataFrame(rows); R.to_csv(W+"templates_table_lag%s.csv"%LAG,index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table_lag%s.csv"%LAG,index=False)
np.savez(W+"template_maps_lag%s.npz"%LAG,**maps)
print(R.groupby(["level","sample","measured","detected"]).size().to_string())
for lev in ("overall","ab_slice","clean_pooled"):
    print(R[R.level==lev][["group","sample","n_target","n_centre_valid","measured","detected","A02_raw_nJy","A02_raw_sigma","A02_norm_frac","A02_norm_sigma","A02_ctrl_raw_nJy"]].to_string())
print("det_pooled primary:")
print(R[(R.level=="det_pooled")&(R["sample"]=="primary")][["group","n_centre_valid","A02_raw_nJy","A02_raw_sigma","A02_norm_frac","A02_norm_sigma","detected"]].to_string())
summ=dict(lag=int(LAG),n_targets=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()))
# headline overall
for smp in ("primary","bright","nullpop"):
    q=R[(R.level=="overall")&(R["sample"]==smp)].iloc[0]
    summ[smp]=dict(A02_raw=float(q.A02_raw_nJy),sigma=float(q.A02_raw_sigma),A02_norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),n=int(q.n_centre_valid))
q=R[(R.level=="clean_pooled")&(R["group"]=="primary_clean")].iloc[0]
summ["primary_clean"]=dict(A02_raw=float(q.A02_raw_nJy),sigma=float(q.A02_raw_sigma),A02_norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),n=int(q.n_centre_valid),n_target=int(q.n_target))
json.dump(summ,open(W+"summary_lag%s.json"%LAG,"w"),indent=1)
print(json.dumps(summ,indent=1))
