import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Per-filter / split-half replication vet of the sole Tier-A novel screen passer (deepvar sec.5 style).
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from astropy.timeseries import LombScargle
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RID=448273; P0=1.188454
exp=pd.read_csv(os.path.join(ROOT,"work/ucd/p1084_p00/exposures.csv")); exp["date"]=exp.t0.str.slice(0,10); expd=exp.set_index("ie")
ens=pd.read_csv(os.path.join(ROOT,"work/muse_deepvar/results/ensemble_offsets.csv")); off={(str(r.date),str(r.filt)):float(r.offset) for _,r in ens.iterrows()}
jit=pd.read_csv(os.path.join(ROOT,"work/muse_deepvar/results/jitter.csv")); jitd=dict(zip(jit.filt,jit.jitter))
det=pq.read_table(os.path.join(ROOT,"work/ucd/p1084_p00/det.parquet"),columns=["lab","ie","filt","psf_flux","psf_flux_err","sn"],filters=[("lab","in",[RID])]).to_pandas()
det["mjd"]=det.ie.map(expd.mjd); det["date"]=det.ie.map(expd.date)
det=det[np.isfinite(det.psf_flux)&(det.psf_flux>0)&(det.sn>=3)].copy()
o=np.array([off.get((str(d),str(f)),0.0) for d,f in zip(det.date,det.filt)]); ap=np.isfinite(o)&(np.abs(o)>=0.02)
det["fc"]=np.where(ap,det.psf_flux/(1+o),det.psf_flux); det["ec"]=np.where(ap,det.psf_flux_err/(1+o),det.psf_flux_err)
ys=[];dys=[];ts=[];fs=[];ds=[]
for filt,ss in det.groupby("filt"):
    med=np.median(ss.fc.values); ys.append(ss.fc.values/med-1); dys.append(np.hypot(ss.ec.values/med,jitd.get(str(filt),0))); ts.append(ss.mjd.values); fs.append(np.array([str(filt)]*len(ss))); ds.append(ss.date.values)
y=np.concatenate(ys);dy=np.concatenate(dys);t=np.concatenate(ts);f=np.concatenate(fs);d=np.concatenate(ds); ordr=np.argsort(t); t,y,dy,f,d=t[ordr],y[ordr],dy[ordr],f[ordr],d[ordr]
def sinfit(t,y,dy,P):
    w=2*np.pi/P; X=np.column_stack([np.cos(w*t),np.sin(w*t)]); W=1/dy
    coef=np.linalg.lstsq(X*W[:,None],y*W,rcond=None)[0]; A=float(np.hypot(*coef)); ph=float(np.arctan2(-coef[1],coef[0])/(2*np.pi)%1.0)
    mv=X@coef; return A,float((mv.max()-mv.min())/2),ph
def lsbest(t,y,dy):
    if len(y)<15: return np.nan,np.nan
    fr=np.arange(1/30,1/0.15,1/(10*66.7)); p=LombScargle(t,y,dy,fit_mean=True).power(fr); k=int(np.argmax(p)); return 1/fr[k],float(p[k])
lines=[f"rid {RID} n={len(y)} dates={len(np.unique(d))} y range [{y.min():.3f},{y.max():.3f}] p95p5={np.percentile(y,95)-np.percentile(y,5):.3f}"]
for filt in sorted(np.unique(f)):
    m=f==filt; Pb,pw=lsbest(t[m],y[m],dy[m]); A,As,ph=sinfit(t[m],y[m],dy[m],P0)
    lines.append(f"filter {filt}: n={int(m.sum())} LSbest P={Pb:.4f} power={pw:.3f} | at P0 amp={A:.3f} sampled-amp={As:.3f} phase={ph:.3f}")
# odd/even date split at P0
ud=sorted(np.unique(d)); 
for lab,sel in [("odd-dates",np.isin(d,ud[0::2])),("even-dates",np.isin(d,ud[1::2]))]:
    Pb,pw=lsbest(t[sel],y[sel],dy[sel]); A,As,ph=sinfit(t[sel],y[sel],dy[sel],P0)
    lines.append(f"{lab}: n={int(sel.sum())} LSbest P={Pb:.4f} power={pw:.3f} | at P0 amp={A:.3f} phase={ph:.3f}")
# outlier sensitivity: clip |y-median|>0.5
m=np.abs(y-np.median(y))<0.5; Pb,pw=lsbest(t[m],y[m],dy[m]); A,As,ph=sinfit(t[m],y[m],dy[m],P0)
lines.append(f"clipped |y-med|<0.5 (n={int(m.sum())} of {len(y)}): LSbest P={Pb:.4f} power={pw:.3f} atP0 amp={A:.3f}")
lines.append("extreme points (|y|>0.5): "+str(sorted([(str(dd),str(ff),round(float(yy),3)) for dd,ff,yy in zip(d,f,y) if abs(yy)>0.5])))
open(os.path.join(ROOT,"work/muse_gaia4var/results/vet_screenobj.txt"),"w").write("\n".join(lines)+"\n")
print("\n".join(lines))
