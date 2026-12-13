import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, glob, numpy as np, pandas as pd
warnings.simplefilter("ignore")
OUT="work/muse_crowdbulge"
don=pd.concat([pd.read_csv(p) for p in sorted(glob.glob(OUT+"/donor_sample_f*_*.csv"))],ignore_index=True)
# recompute nn excluding self: donor-sample cut subset per (field,det) as reference (approximate, sample-based)
from scipy.spatial import cKDTree
don["nn_excl"]=np.nan
for (f_,d_),g in don.groupby(["field","det"]):
    snr_=g.psf_flux.values/g.psf_flux_err.values
    cm=(snr_>=10)&(g.mag.values<=22.5)&(g.sharpness.values>=0.35)&(g.sharpness.values<=1.10)
    ref=g[cm]; tr=cKDTree(np.c_[ref.x_psf.values,ref.y_psf.values])
    dd,_=tr.query(np.c_[g.x_psf.values,g.y_psf.values],k=2,workers=1)
    vals=np.where(cm,dd[:,1],dd[:,0])*0.107926
    don.loc[g.index,"nn_excl"]=vals
don["nncut_arcsec"]=don["nn_excl"]
print("donors",len(don),don.groupby("field").size().to_dict(),flush=True)
rng=np.random.default_rng(20261212)
mags=np.arange(20.25,25.76,0.5); NTRIAL=2000
def run(true_flux_sign, label, shuffle_q=False):
    rows=[]
    for field in [0,3,5]:
        pool0=don[don.field==field]
        qlabels=pool0.q_cut.values.copy()
        if shuffle_q: rng.shuffle(qlabels)
        pool=pool0.assign(q_use=qlabels)
        for tm in mags:
            tf=(10**((31.4-tm)/2.5))*true_flux_sign
            sel=pool[np.abs(pool.mag.values-tm)<=0.75]
            widened=0
            if len(sel)<500:
                sel=pool[np.abs(pool.mag.values-tm)<=1.5]; widened=1
            if len(sel)==0:
                rows.append(dict(kind=label,field=field,mag_true=tm,q=-1,n=0,rec=np.nan,rec5=np.nan,widened=widened)); continue
            idx=rng.integers(0,len(sel),size=NTRIAL); dsel=sel.iloc[idx]
            obs=tf+rng.normal(0,dsel.psf_flux_err.values)
            snr=obs/dsel.psf_flux_err.values
            rec=((snr>=10)&(dsel.sharpness.values>=0.35)&(dsel.sharpness.values<=1.10))
            rec5=((snr>=5)&(dsel.sharpness.values>=0.35)&(dsel.sharpness.values<=1.10))
            rows.append(dict(kind=label,field=field,mag_true=float(tm),q=-1,n=NTRIAL,rec=float(rec.mean()),rec5=float(rec5.mean()),widened=widened,ndonor=len(sel)))
            for q in range(5):
                m=dsel.q_use.values==q
                if m.sum()<20: continue
                rows.append(dict(kind=label,field=field,mag_true=float(tm),q=int(q),n=int(m.sum()),rec=float(rec[m].mean()),rec5=float(rec5[m].mean()),widened=widened,ndonor=len(sel)))
            for lab,m in [("nnlt1.1",dsel.nncut_arcsec.values<1.1),("nnge1.1",dsel.nncut_arcsec.values>=1.1)]:
                if m.sum()<20: continue
                rows.append(dict(kind=label,field=field,mag_true=float(tm),q=lab,n=int(m.sum()),rec=float(rec[m].mean()),rec5=float(rec5[m].mean()),widened=widened,ndonor=len(sel)))
    return pd.DataFrame(rows)
res=pd.concat([run(1,"real"),run(0,"blank"),run(-1,"inv"),run(1,"shufq",shuffle_q=True)],ignore_index=True)
res.to_csv(OUT+"/catalogue_recovery.csv",index=False)
print(res[(res.q==-1)&(res.kind=="real")].pivot(index="mag_true",columns="field",values="rec").to_string())
print("blank max rec",res[res.kind=="blank"].rec.max(),"inv max",res[res.kind=="inv"].rec.max())
print("DONE")
