import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import glob, numpy as np, pandas as pd, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stamps_lib import AP02, AP04
LAG=sys.argv[1]
assert LAG in ("9",), LAG
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapskep/"
T=pd.read_csv(W+"targets_lag%s.csv"%LAG,dtype={"prog":str}); T["tid"]=np.arange(len(T)); N=len(T)
stamps=np.full((N,3,41,41),np.nan,dtype=np.float32); valid=np.zeros((N,3),bool)
for fn in sorted(glob.glob(W+"stamps_img_lag%s/*.npz"%LAG)):
    z=np.load(fn); stamps[z["tids"]]=z["stamps"]; valid[z["tids"]]=z["valid"]
sc=np.load(W+"aperture_scalars_lag%s.npz"%LAG); A02=sc["A02"]
kron=T["kron"].to_numpy(float)
rows=[]
def proc(level,label,idx,smp_override=None):
    smp=smp_override or str(T["sample"].iloc[idx[0]])
    c=stamps[idx,0][valid[idx,0]]; ctrl=np.concatenate([stamps[idx,1][valid[idx,1]],stamps[idx,2][valid[idx,2]]],axis=0)
    if len(c)<15 or len(ctrl)==0: return
    with np.errstate(all="ignore"):
        medsig=np.nanmedian(c,axis=0)-np.nanmedian(ctrl,axis=0)
        cn=c/kron[idx][valid[idx,0],None,None]; ctrln=np.concatenate([stamps[idx,1][valid[idx,1]]/kron[idx][valid[idx,1],None,None],stamps[idx,2][valid[idx,2]]/kron[idx][valid[idx,2],None,None]],axis=0)
        medsign=np.nanmedian(cn,axis=0)-np.nanmedian(ctrln,axis=0)
    # per-target paired A02
    cmask=valid[idx,0]; paired=[]
    for ii in idx[cmask]:
        cc=[A02[ii,s] for s in (1,2) if valid[ii,s]]
        if cc: paired.append(A02[ii,0]-np.mean(cc))
    paired=np.array(paired)
    rows.append(dict(level=level,group=label,sample=smp,n_centre=int(len(c)),
        median_stack_A02_raw=float(np.nansum(medsig[AP02])),median_stack_A04_raw=float(np.nansum(medsig[AP04])),
        median_stack_A02_norm=float(np.nansum(medsign[AP02])),
        paired_median_A02_raw=float(np.median(paired)) if len(paired) else np.nan,
        paired_p16=float(np.percentile(paired,16)) if len(paired) else np.nan,
        paired_p84=float(np.percentile(paired,84)) if len(paired) else np.nan,
        paired_n=int(len(paired))))
for (det,smp),g in T.groupby(["det","sample"]):
    detlab="wfi%02d"%det
    idx=g.index.to_numpy(); smp0=str(T["sample"].iloc[idx[0]])
    # reuse proc with det_pooled label; sample column comes from first row (correct here)
    proc("det_pooled",detlab,idx)
for smp,g in T.groupby("sample"):
    proc("overall","all_%s"%smp,g.index.to_numpy())
P=T[T["sample"]=="primary"]
proc("ab_slice","primary_ab15_16",P[P.ab<16].index.to_numpy())
proc("ab_slice","primary_ab16_17",P[P.ab>=16].index.to_numpy())
Nn=T[T["sample"]=="nullpop"]
proc("ab_slice","nullpop_ab19_20",Nn[Nn.ab<20].index.to_numpy())
proc("ab_slice","nullpop_ab20_21",Nn[Nn.ab>=20].index.to_numpy())
Pcl=P[(~P["contam_mid1"].astype(bool))&(~P["contam_mid2"].astype(bool))&(~P["contam_mid3"].astype(bool))&(~P["contam_mid4"].astype(bool))&(~P["contam_mid5"].astype(bool))&(~P["contam_mid6"].astype(bool))&(~P["contam_mid7"].astype(bool))&(~P["contam_mid8"].astype(bool))&(~P["contam9_direct"].astype(bool))]
proc("clean_pooled","primary_clean",Pcl.index.to_numpy(),smp_override="primary_clean")
R=pd.DataFrame(rows); R.to_csv(W+"median_table_lag%s.csv"%LAG,index=False)
print(R.to_string())
