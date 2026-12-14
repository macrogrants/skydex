import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import AP02, AP04
ROOT="the project root"; W=ROOT+"/work/muse_lag2maps1061/"
T=pd.read_csv(W+"targets_by_lag.csv",dtype={"prog":str})
T=T[~T.excluded.astype(bool)].reset_index(drop=True); T["rid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img/*.npz")):
    z=np.load(fn); stamps[z["rids"]]=z["stamps"]; valid[z["rids"]]=z["valid"]
sc=np.load(W+"aperture_scalars.npz"); A02=sc["A02"]
kron=T["kron"].to_numpy(float); rows=[]
def proc(lag,level,label,idx,smp):
    idx=np.asarray(idx)
    if len(idx)==0: return
    c=stamps[idx,0][valid[idx,0]]; ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0) if valid[idx,1:].any() else np.empty((0,41,41),np.float32)
    if len(c)<15 or len(ctrl)==0: return
    with np.errstate(all="ignore"):
        medsig=np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)
        cn=c/kron[idx][valid[idx,0],None,None]
        ctrln=np.concatenate([stamps[idx,1][valid[idx,1]]/kron[idx][valid[idx,1],None,None],stamps[idx,2][valid[idx,2]]/kron[idx][valid[idx,2],None,None]],axis=0)
        medsign=np.nanmedian(cn,axis=0)-np.nanmedian(ctrln,axis=0)
    paired=[]
    for ii in idx[valid[idx,0]]:
        cc=[A02[ii,s] for s in (1,2) if valid[ii,s]]
        if cc: paired.append(A02[ii,0]-np.mean(cc))
    paired=np.array(paired)
    rows.append(dict(lag=int(lag),level=level,group=label,sample=smp,n_centre=int(len(c)),
        median_stack_A02_raw=float(np.nansum(medsig[AP02])),median_stack_A04_raw=float(np.nansum(medsig[AP04])),
        median_stack_A02_norm=float(np.nansum(medsign[AP02])),
        paired_median_A02_raw=float(np.median(paired)) if len(paired) else np.nan,
        paired_p16=float(np.percentile(paired,16)) if len(paired) else np.nan,
        paired_p84=float(np.percentile(paired,84)) if len(paired) else np.nan,
        paired_n=int(len(paired))))
for lag in (2,3):
    Tl=T[T.lag==lag]
    for smp,g in Tl.groupby("sample"): proc(lag,"overall","all_%s"%smp,g.index.to_numpy(),str(smp))
    for (filt,smp),g in Tl.groupby(["filt","sample"]): proc(lag,"filt_pooled",str(filt),g.index.to_numpy(),str(smp))
    for (det,smp),g in Tl.groupby(["det","sample"]): proc(lag,"det_pooled","wfi%02d"%det,g.index.to_numpy(),str(smp))
    for (filt,det,smp),g in Tl.groupby(["filt","det","sample"]): proc(lag,"filt_det","%s_wfi%02d"%(filt,det),g.index.to_numpy(),str(smp))
    P=Tl[Tl["sample"]=="primary"]
    proc(lag,"ab_slice","primary_ab16_17",P[(P.ab>=16)&(P.ab<17)].index.to_numpy(),"primary_ab16_17")
    proc(lag,"ab_slice","primary_ab17_18",P[(P.ab>=17)&(P.ab<18)].index.to_numpy(),"primary_ab17_18")
    B=Tl[Tl["sample"]=="bright"]
    proc(lag,"ab_slice","bright_ab_lt15",B[B.ab<15].index.to_numpy(),"bright_ab_lt15")
    proc(lag,"ab_slice","bright_ab15_16",B[(B.ab>=15)&(B.ab<16)].index.to_numpy(),"bright_ab15_16")
    Nn=Tl[Tl["sample"]=="nullpop"]
    proc(lag,"ab_slice","nullpop_ab19_20",Nn[(Nn.ab>=19)&(Nn.ab<20)].index.to_numpy(),"nullpop_ab19_20")
    proc(lag,"ab_slice","nullpop_ab20_21",Nn[(Nn.ab>=20)&(Nn.ab<21)].index.to_numpy(),"nullpop_ab20_21")
R=pd.DataFrame(rows); R.to_csv(W+"median_table.csv",index=False)
print(R[R.level.isin(["overall","filt_pooled"])].to_string())
print("det primary median range by lag:")
for lag in (2,3):
    q=R[(R.lag==lag)&(R.level=="det_pooled")&(R["sample"]=="primary")]
    print(lag, q.median_stack_A02_raw.min() if len(q) else None, q.median_stack_A02_raw.max() if len(q) else None, "ndet",len(q))
