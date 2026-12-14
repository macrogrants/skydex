import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, json, numpy as np, pandas as pd, sys
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsecliptic/"; LW=ROOT+"/work/muse_eclipticpersistencemap/"
sys.path.insert(0, ROOT+"/code/muse_lag9mapsecliptic")
T=pd.read_csv(W+"targets_kept.csv",dtype={"succ_exp":str,"succ_filt":str}); T["tid"]=np.arange(len(T))
N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
print("loaded stamps",stamps.shape,"centre valid",int(valid[:,0].sum()),"ctrl valid",int(valid[:,1:].sum()))
from stamps_lib import RR, AP02, AP04
def aparr(mask): return np.nansum(stamps[:,:,mask],axis=2)
A02=aparr(AP02); A04=aparr(AP04); kron=T["kron"].to_numpy(float)
np.savez(W+"aperture_scalars.npz",A02=A02,A04=A04,valid=valid,orig_tid=T["orig_tid"].to_numpy(int),lag=T["lag"].to_numpy(int))
RADIAL=[(0,1),(1,2),(2,3),(3,5),(5,8),(8,12),(12,20)]
SAMPLES=["S120","S294","S307","S307Q"]
LAGS=[9]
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
            kk=np.concatenate([arr[sel[valid[sel,si]],si] for si in (1,2) if valid[sel,si].any()]) if any(valid[sel,si].any() for si in (1,2)) else np.array([])
            return cc-(np.mean(kk) if len(kk) else np.nan)
        out.append([sig(A02),sig(A04),sig(An02)])
    return np.nanstd(np.array(out),axis=0)
rows=[]; radrows=[]; maps={}
symclean_overall={}
def process(level,label,idx,lag,esample,mapsample):
    idx=np.asarray(idx,int)
    gm=group_maps(idx)
    nc=int(valid[idx,0].sum()) if len(idx) else 0; nctrl=int(valid[idx,1:].sum()) if len(idx) else 0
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
        s02,s04,s02n=[float(v) for v in boot(idx,20261214+lag*7919+len(idx))]
    else:
        s02=s04=s02n=np.nan
    det=bool(measured and np.isfinite(s02) and s02>0 and a02r>0 and a02r>3*s02 and abs(ctrl02)<=3*s02 and a02m>0 and paired_med>0)
    if level=="overall":
        sc=symclean_overall.get((lag,esample,mapsample),np.nan)
        if mapsample=="primary":
            det=bool(det and np.isfinite(sc) and sc>0)
    row=dict(level=level,group=label,lag=int(lag),esample=esample,sample=mapsample,n_target=int(len(idx)),n_centre_valid=nc,n_ctrl_stamps=nctrl,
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
        radrows.append(dict(level=level,group=label,lag=int(lag),esample=esample,sample=mapsample,rlo=lo,rhi=hi,
            signal_mean=float(np.nanmean(sr[m])) if np.isfinite(sr[m]).any() else np.nan,
            signal_med=float(np.nanmean(sm[m])) if np.isfinite(sm[m]).any() else np.nan,
            ctrl_mean=float(np.nanmean(gm["raw"]["ctrl_mean"][m])) if np.isfinite(gm["raw"]["ctrl_mean"][m]).any() else np.nan,
            centre_mean=float(np.nanmean(gm["raw"]["centre_mean"][m])) if np.isfinite(gm["raw"]["centre_mean"][m]).any() else np.nan))
    key="lag%d|%s|%s|%s|%s"%(lag,level,label,esample,mapsample)
    maps[key+"|signal_mean"]=sr.astype(np.float32); maps[key+"|signal_med"]=sm.astype(np.float32)
    maps[key+"|signal_norm"]=sn.astype(np.float32); maps[key+"|ctrl_mean"]=gm["raw"]["ctrl_mean"].astype(np.float32)
    return row
for lag in LAGS:
    for es in SAMPLES:
        P=T[(T["lag"]==lag)&(T["sample"]==es)&(T.samplelabel=="primary")]
        if len(P)==0: continue
        med_dens=float(np.median(P["succ_dens16"]))
        splits=[
         ("symclean3", P[P.symclean3.astype(bool)].index.to_numpy()),
         ("not_symclean3", P[~P.symclean3.astype(bool)].index.to_numpy()),
         ("dens16_le_med", P[P.succ_dens16<=med_dens].index.to_numpy()),
         ("dens16_gt_med", P[P.succ_dens16>med_dens].index.to_numpy()),
        ]
        for lab,idx in splits:
            r=process("crowd_primary_%s"%es,lab,idx,lag,es,"primary")
            if lab=="symclean3": symclean_overall[(lag,es,"primary")]=r["A02_mean_nJy"]
    Tl=T[T["lag"]==lag]
    for (es,smp),g in Tl.groupby(["sample","samplelabel"]):
        process("overall","all_%s"%es,g.index.to_numpy(),lag,es,smp)
    for (es,det,smp),g in Tl.groupby(["sample","det","samplelabel"]):
        process("det_pooled","wfi%02d"%int(det),g.index.to_numpy(),lag,es,smp)
    for (es,filt,smp),g in Tl.groupby(["sample","filt","samplelabel"]):
        process("filt_pooled",str(filt),g.index.to_numpy(),lag,es,smp)
    for (es,item,smp),g in Tl.groupby(["sample","item_id","samplelabel"]):
        process("item_pooled",str(item),g.index.to_numpy(),lag,es,smp)
    for (es,filt,det,smp),g in Tl.groupby(["sample","filt","det","samplelabel"]):
        process("filt_det","%s_wfi%02d"%(filt,int(det)),g.index.to_numpy(),lag,es,smp)
R=pd.DataFrame(rows); R.to_csv(W+"templates_table.csv",index=False)
pd.DataFrame(radrows).to_csv(W+"radial_table.csv",index=False)
np.savez(W+"template_maps.npz",**maps)
print(R.groupby(["lag","level","esample","sample","measured","detected"]).size().to_string())
cols=["level","group","lag","esample","sample","n_target","n_centre_valid","measured","detected","A02_mean_nJy","A02_mean_sigma","A02_med_nJy","paired_med_A02_nJy","centre_med_A02_nJy","A02_ctrl_nJy"]
for lev in ["overall"]+["crowd_primary_%s"%s for s in SAMPLES]:
    print(R[R.level==lev][cols].to_string())
summ=dict(n_targets=len(T),n_by_lag={str(l):int((T["lag"]==l).sum()) for l in LAGS},
  n_centre_valid=int(valid[:,0].sum()),n_ctrl_valid=int(valid[:,1:].sum()),
  groups_measured=int(R.measured.sum()),groups_detected=int(R.detected.sum()),groups_defined=int(len(R)))
for lag in LAGS:
    summ["lag%d"%lag]={}
    for es in SAMPLES:
        summ["lag%d"%lag][es]={}
        for smp in ("primary","bright","nullpop"):
            q=R[(R.level=="overall")&(R.lag==lag)&(R.esample==es)&(R["sample"]==smp)]
            if len(q):
                q=q.iloc[0]
                summ["lag%d"%lag][es][smp]=dict(A02_mean=float(q.A02_mean_nJy),sigma=float(q.A02_mean_sigma),A04_mean=float(q.A04_mean_nJy),
                    A02_med=float(q.A02_med_nJy),A04_med=float(q.A04_med_nJy),paired_med=float(q.paired_med_A02_nJy),
                    centre_med=float(q.centre_med_A02_nJy),ctrl=float(q.A02_ctrl_nJy),norm=float(q.A02_norm_frac),sigma_norm=float(q.A02_norm_sigma),
                    peak_mean=float(q.peak_mean),peak_med=float(q.peak_med),detected=bool(q.detected),measured=bool(q.measured),n=int(q.n_centre_valid),ntarget=int(q.n_target))
        cq=R[(R.lag==lag)&(R.level=="crowd_primary_%s"%es)]
        summ["lag%d"%lag][es]["crowd"]={r.group:dict(A02_mean=float(r.A02_mean_nJy),sigma=float(r.A02_mean_sigma),A02_med=float(r.A02_med_nJy),paired_med=float(r.paired_med_A02_nJy),n=int(r.n_centre_valid)) for r in cq.itertuples()}
json.dump(summ,open(W+"summary.json","w"),indent=1)
# --- decay diagnostics (frozen in RULES; diagnostic only) ---
L1=json.load(open(LW+"summary.json")); L23=json.load(open(ROOT+"/work/muse_lag2mapsecliptic/summary.json")); L4=json.load(open(ROOT+"/work/muse_lag4mapsecliptic/summary.json")); L5=json.load(open(ROOT+"/work/muse_lag5mapsecliptic/summary.json")); L6=json.load(open(ROOT+"/work/muse_lag6mapsecliptic/summary.json"))
import os as _os
L7=json.load(open(ROOT+"/work/muse_lag7mapsecliptic/summary.json")) if _os.path.exists(ROOT+"/work/muse_lag7mapsecliptic/summary.json") else {}
L8=json.load(open(ROOT+"/work/muse_lag8mapsecliptic/summary.json")) if _os.path.exists(ROOT+"/work/muse_lag8mapsecliptic/summary.json") else {}
z1=np.load(LW+"aperture_scalars.npz"); A1=z1["A02"]; V1=z1["valid"]
def paired1(ot):
    if not (V1[ot,0] and V1[ot,1:].any()): return np.nan
    return float(A1[ot,0]-np.mean(A1[ot,1:][V1[ot,1:]]))
drows=[]
for lag in LAGS:
    for es in SAMPLES:
        for smp in ("primary","bright","nullpop"):
            cur=summ["lag%d"%lag].get(es,{}).get(smp)
            ref=L1.get(es,{}).get(smp)
            if cur is None or ref is None: continue
            idx=T[(T["lag"]==lag)&(T["sample"]==es)&(T.samplelabel==smp)].index.to_numpy()
            ratios=[]
            for i in idx:
                if valid[i,0] and valid[i,1:].any():
                    pL=float(A02[i,0]-np.mean(A02[i,1:][valid[i,1:]]))
                    p1=paired1(int(T["orig_tid"].iloc[i]))
                    if np.isfinite(p1) and p1>30.0: ratios.append(pL/p1)
            r2=((L23.get("lag2",{}).get(es,{}) or {}).get(smp) or {}); r3=((L23.get("lag3",{}).get(es,{}) or {}).get(smp) or {}); r4=((L4.get("lag4",{}).get(es,{}) or {}).get(smp) or {}); r5=((L5.get("lag5",{}).get(es,{}) or {}).get(smp) or {}); r6=((L6.get("lag6",{}).get(es,{}) or {}).get(smp) or {}); r7=((L7.get("lag7",{}).get(es,{}) or {}).get(smp) or {}); r8=((L8.get("lag8",{}).get(es,{}) or {}).get(smp) or {})
            drows.append(dict(lag=lag,esample=es,sample=smp,A02_mean_lag2=r2.get("A02_mean"),A02_mean_lag3=r3.get("A02_mean"),ratio_mean_lag2=(cur["A02_mean"]/r2["A02_mean"] if r2.get("A02_mean") not in (0,None) and np.isfinite(r2.get("A02_mean",np.nan)) else np.nan),ratio_mean_lag3=(cur["A02_mean"]/r3["A02_mean"] if r3.get("A02_mean") not in (0,None) and np.isfinite(r3.get("A02_mean",np.nan)) else np.nan),A02_mean_lag4=r4.get("A02_mean"),ratio_mean_lag4=(cur["A02_mean"]/r4["A02_mean"] if r4.get("A02_mean") not in (0,None) and np.isfinite(r4.get("A02_mean",np.nan)) else np.nan),A02_mean_lag5=r5.get("A02_mean"),ratio_mean_lag5=(cur["A02_mean"]/r5["A02_mean"] if r5.get("A02_mean") not in (0,None) and np.isfinite(r5.get("A02_mean",np.nan)) else np.nan),A02_mean_lag6=r6.get("A02_mean"),ratio_mean_lag6=(cur["A02_mean"]/r6["A02_mean"] if r6.get("A02_mean") not in (0,None) and np.isfinite(r6.get("A02_mean",np.nan)) else np.nan),A02_mean_lag7=r7.get("A02_mean"),ratio_mean_lag7=(cur["A02_mean"]/r7["A02_mean"] if r7.get("A02_mean") not in (0,None) and np.isfinite(r7.get("A02_mean",np.nan)) else np.nan),A02_mean_lag8=r8.get("A02_mean"),ratio_mean_lag8=(cur["A02_mean"]/r8["A02_mean"] if r8.get("A02_mean") not in (0,None) and np.isfinite(r8.get("A02_mean",np.nan)) else np.nan),
                A02_mean_lagL=cur["A02_mean"],A02_mean_sigma=cur["sigma"],A02_mean_lag1=ref["A02_mean"],
                ratio_mean=(cur["A02_mean"]/ref["A02_mean"] if ref["A02_mean"] not in (0,None) and np.isfinite(ref["A02_mean"]) else np.nan),
                A02_med_lagL=cur["A02_med"],A02_med_lag1=ref["A02_med"],
                ratio_med=(cur["A02_med"]/ref["A02_med"] if ref["A02_med"] not in (0,None) and np.isfinite(ref["A02_med"]) else np.nan),
                paired_ratio_med=(float(np.median(ratios)) if ratios else np.nan),paired_n=len(ratios),
                n_lagL=cur["n"],n_lag1=ref["n"]))
D=pd.DataFrame(drows); D.to_csv(W+"decay_table.csv",index=False)
print("\nDECAY\n",D.to_string())
print(json.dumps(summ,indent=1))
