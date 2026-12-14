import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import RR, AP02, AP04
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1043/"
T=pd.read_csv(W+"targets_all.csv",dtype={"succ_exp":str})
T["tid"]=np.arange(len(T))
N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); tids=z["tids"]; stamps[tids]=z["stamps"]; valid[tids]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()))
def aparr(mask):
    return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04)
norm=T["normflux"].to_numpy(float)
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid)
# paired diagnostic per target: centre A02 - mean shifted A02s (valid ctrls)
paired=np.full(N,np.nan)
for i in range(N):
    if valid[i,0] and valid[i,1:].any():
        paired[i]=A02[i,0]-np.mean(A02[i,1:][valid[i,1:]])
T["paired_A02"]=paired
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
def group_maps(idx):
    c=stamps[idx,0][valid[idx,0]] if (valid[idx,0]).any() else np.empty((0,41,41),np.float32)
    ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0) if len(idx) else np.empty((0,41,41),np.float32)
    cn=c/norm[idx][valid[idx,0],None,None] if len(c) else c
    ctrln=np.concatenate([(stamps[idx,1][valid[idx,1]]/norm[idx][valid[idx,1],None,None]) if valid[idx,1].any() else np.empty((0,41,41),np.float32),
                          (stamps[idx,2][valid[idx,2]]/norm[idx][valid[idx,2],None,None]) if valid[idx,2].any() else np.empty((0,41,41),np.float32)],axis=0) if len(idx) else np.empty((0,41,41),np.float32)
    with np.errstate(all="ignore"):
        cm=np.nanmean(c,axis=0) if len(c) else np.full((41,41),np.nan)
        km=np.nanmean(ctrl,axis=0) if len(ctrl) else np.full((41,41),np.nan)
        cnm=np.nanmean(cn,axis=0) if len(cn) else np.full((41,41),np.nan)
        knm=np.nanmean(ctrln,axis=0) if len(ctrln) else np.full((41,41),np.nan)
    return dict(centre_raw=cm,ctrl_raw=km,signal_raw=cm-km,centre_norm=cnm,ctrl_norm=knm,signal_norm=cnm-knm)
def boot(idx,seed,arr_list):
    rng=np.random.default_rng(seed); n=len(idx); out=[]
    for b in range(200):
        sel=idx[rng.integers(0,n,n)]
        vals=[]
        for arr in arr_list:
            m=valid[sel,0]
            cc=np.mean(arr[sel[m],0]) if m.any() else np.nan
            kk=np.concatenate([arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
            vals.append(cc-(np.mean(kk) if len(kk) else np.nan))
        out.append(vals)
    return np.nanstd(np.array(out),axis=0)
rows=[]; radrows=[]; maps={}
An02=A02/norm[:,None]; An04=A04/norm[:,None]
def process(level,label,smp,tsamp,lag,idx):
    idx=np.asarray(idx,dtype=int)
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()); nctrl=int(valid[idx,1:].sum())
    measured = nc>=15
    def ap(mp,mask): return float(np.nansum(mp[mask])) if mp is not None else np.nan
    a02r=ap(gm["signal_raw"],AP02); a04r=ap(gm["signal_raw"],AP04)
    a02c=ap(gm["ctrl_raw"],AP02); a02n=ap(gm["signal_norm"],AP02); a04n=ap(gm["signal_norm"],AP04); a02cn=ap(gm["ctrl_norm"],AP02)
    peak=float(np.nanmax(gm["signal_raw"][RR<=2])) if nc else np.nan
    if measured and len(idx)>=15:
        s02,s04,s02n=boot(idx,20261214+len(idx),[A02,A04,An02])
        s02=float(s02); s04=float(s04); s02n=float(s02n)
    else:
        s02=s04=s02n=np.nan
    det = bool(measured and np.isfinite(s02) and a02r>3*s02 and abs(a02c)<=3*s02)
    pv=paired[idx]; pv=pv[np.isfinite(pv)]
    row=dict(level=level,group=label,sample=smp,tilesamp=tsamp,lag=int(lag),n_target=len(idx),n_centre_valid=nc,n_ctrl_stamps=nctrl,
        measured=bool(measured),detected=det,
        ab_median=float(np.median(T["ab"].iloc[idx])) if len(idx) else np.nan,
        frac_ab_lt15=float(np.mean(T["ab"].iloc[idx].to_numpy(float)<15)) if len(idx) else np.nan,
        median_normflux=float(np.median(norm[idx])) if len(idx) else np.nan,
        paired_med_A02=float(np.median(pv)) if len(pv)>=5 else np.nan, n_paired=int(len(pv)),
        A02_raw_nJy=a02r,A02_raw_sigma=s02,A04_raw_nJy=a04r,A04_raw_sigma=s04,peak_nJy_pix=peak,A02_ctrl_raw_nJy=a02c,
        A02_norm_frac=a02n,A02_norm_sigma=s02n,A04_norm_frac=a04n,A02_ctrl_norm_frac=a02cn)
    rows.append(row)
    for lo,hi in RADIAL:
        m=(RR>=lo)&(RR<hi)
        radrows.append(dict(level=level,group=label,sample=smp,tilesamp=tsamp,lag=int(lag),rlo=lo,rhi=hi,
            signal_raw=float(np.nanmean(gm["signal_raw"][m])),ctrl_raw=float(np.nanmean(gm["ctrl_raw"][m])),centre_raw=float(np.nanmean(gm["centre_raw"][m]))))
    key="%s|%s|%s|%s|lag%d"%(level,label,smp,tsamp,int(lag))
    maps[key+"|signal_raw"]=gm["signal_raw"].astype(np.float32); maps[key+"|signal_norm"]=gm["signal_norm"].astype(np.float32)
    maps[key+"|ctrl_raw"]=gm["ctrl_raw"].astype(np.float32)
    maps[key+"|centre_raw"]=gm["centre_raw"].astype(np.float32)
    return row
for (lag,ts,smp),g in T.groupby(["lag","tilesamp","mapsample"]):
    process("overall","all",str(smp),str(ts),int(lag),g.index.to_numpy())
for (lag,ts,pair,smp),g in T.groupby(["lag","tilesamp","pair_id","mapsample"]):
    process("pair",str(pair),str(smp),str(ts),int(lag),g.index.to_numpy())
for (lag,ts,det,smp),g in T.groupby(["lag","tilesamp","det","mapsample"]):
    process("det_pooled","wfi%02d"%int(det),str(smp),str(ts),int(lag),g.index.to_numpy())
# PR1412 AB subgroup for primary (lag x samp x lt15 / 15-16)
for lag in (2,3):
    for ts in ("A","B"):
        base=T[(T.lag==lag)&(T.tilesamp==ts)&(T.mapsample=="primary")]
        for lab,sub in (("ab_lt15",base[base.ab<15]),("ab_15_16",base[(base.ab>=15)&(base.ab<16)])):
            process("absub",lab,"primary",ts,lag,sub.index.to_numpy())
R=pd.DataFrame(rows); R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["level","lag","tilesamp","sample","measured","detected"]).size().to_string())
for lev in ("overall",):
    print(R[R.level==lev][["group","lag","tilesamp","sample","n_target","n_centre_valid","measured","detected","A02_raw_nJy","A02_raw_sigma","paired_med_A02","A02_norm_frac","A02_norm_sigma","A02_ctrl_raw_nJy"]].to_string())
print("det_pooled A primary lag2:")
print(R[(R.level=="det_pooled")&(R.lag==2)&(R.tilesamp=="A")&(R["sample"]=="primary")][["group","n_centre_valid","A02_raw_nJy","A02_raw_sigma","A02_norm_frac","detected"]].to_string())
summ=dict(n_target_lag_rows=int(N),n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()),
  n_images=int(T.drop_duplicates(["lag","succ_exp","succ_filt","det"]).shape[0]))
for lag in (2,3):
    for ts in ("A","B"):
        for smp in ("primary","sat1618","nullpop"):
            q=R[(R.level=="overall")&(R.lag==lag)&(R.tilesamp==ts)&(R["sample"]==smp)]
            if len(q):
                q=q.iloc[0]
                summ["lag%d_%s_%s"%(lag,ts,smp)]=dict(A02_raw=float(q.A02_raw_nJy),sigma=float(q.A02_raw_sigma),A02_norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),n=int(q.n_centre_valid),detected=bool(q.detected),paired_med=float(q.paired_med_A02))
json.dump(summ,open(W+"summary.json","w"),indent=1)
print(json.dumps(summ,indent=1))
