import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree
# Catalogue-level injections per RULES.md + Amendment A1.
RA0,DEC0=80.5,-69.5; COSD=np.cos(np.deg2rad(DEC0)); CELL=2.0
cut=pd.read_parquet("work/muse_crowding/d0_cut_crowding.parquet")
meta=json.load(open("work/muse_crowding/crowding_meta.json")); edges=np.array(meta["N30_edges_sourceweighted"][1:-1]); print("edges",edges,flush=True)
# N30 grid from cut sources
x0=cut.xi.min()-32; y0=cut.eta.min()-32; x1=cut.xi.max()+32; y1=cut.eta.max()+32
nx=int(np.ceil((x1-x0)/CELL)); ny=int(np.ceil((y1-y0)/CELL)); grid=np.zeros((ny,nx),dtype=np.float32)
ix=np.clip(((cut.xi.values-x0)/CELL).astype(int),0,nx-1); iy=np.clip(((cut.eta.values-y0)/CELL).astype(int),0,ny-1); np.add.at(grid,(iy,ix),1.0)
rr=int(np.ceil(30.0/CELL)); yy,xx=np.mgrid[-rr:rr+1,-rr:rr+1]; kern=((xx*CELL)**2+(yy*CELL)**2<=900).astype(np.float32)
conv=fftconvolve(grid,kern,mode="same"); del grid
tree=cKDTree(np.c_[cut.xi.values,cut.eta.values])
rows_all=[]
for i in range(1,19):
    det=f"wfi{i:02d}"; t=pq.read_table(f"work/lmc/lc/{det}_d0_ref.parquet",columns=["ra","dec","psf_flux","psf_flux_err","sharpness"]).to_pandas()
    ok=(t.psf_flux.values>0)&(t.psf_flux_err.values>0)&np.isfinite(t.ra.values)&np.isfinite(t.sharpness.values)
    t=t[ok]; xi=(t.ra.values-RA0)*COSD*3600.0; eta=(t.dec.values-DEC0)*3600.0
    mag=31.4-2.5*np.log10(t.psf_flux.values); snr=t.psf_flux.values/t.psf_flux_err.values
    iscut=(snr>=10)&(mag<=22.5)&(t.sharpness.values>=0.35)&(t.sharpness.values<=1.10)
    gx=np.clip(((xi-x0)/CELL).astype(int),0,nx-1); gy=np.clip(((eta-y0)/CELL).astype(int),0,ny-1); N30=conv[gy,gx].copy()
    N30[iscut]-=1.0
    dd,_=tree.query(np.c_[xi,eta],k=2,workers=1); nn=np.where(iscut,dd[:,1],dd[:,0])
    q=np.clip(np.digitize(N30,edges),0,4)
    rows_all.append(pd.DataFrame(dict(mag=mag,ferr=t.psf_flux_err.values,sharp=t.sharpness.values,q=q,nn_arcsec=nn)))
    print(det,len(t),flush=True)
d=pd.concat(rows_all,ignore_index=True); print("uncut donors",len(d),d.groupby("q").size().to_dict(),flush=True)
rng=np.random.default_rng(20261212); NT=2000; mag_centres=np.arange(20.25,25.76,0.5)
flux_of=lambda m: 10**((31.4-m)/2.5); rows=[]; ctrl=[]
for q in range(5):
    pool=d[d.q.values==q]; order=np.argsort(pool.mag.values)
    pm,pe,ps,pnn=pool.mag.values[order],pool.ferr.values[order],pool.sharp.values[order],pool.nn_arcsec.values[order]
    for mt in mag_centres:
        for wid in (0.75,1.5,3.0):
            lo=np.searchsorted(pm,mt-wid); hi=np.searchsorted(pm,mt+wid)
            if hi-lo>=500 or wid==3.0: break
        idx=rng.integers(lo,hi,size=NT); err=pe[idx]; sharp=ps[idx]; nn=pnn[idx]; tf=flux_of(mt)
        for kind,tflux in [("real",tf),("blank",0.0),("inv",-tf)]:
            obs=tflux+rng.normal(0,err); snr=obs/np.where(err>0,err,np.nan); magobs=31.4-2.5*np.log10(np.clip(obs,1e-9,None))
            rec10=(snr>=10)&(sharp>=0.35)&(sharp<=1.10); rec5=(snr>=5)&(sharp>=0.35)&(sharp<=1.10); recsamp=rec10&(magobs<=22.5)
            if kind=="real":
                rows.append(dict(kind=kind,q=q,mag_true=float(mt),n=NT,donor_width=wid,ndonor=int(hi-lo),frac10=float(rec10.mean()),frac10_err=float(np.sqrt(rec10.mean()*(1-rec10.mean())/NT)),frac5=float(rec5.mean()),frac_samp=float(recsamp.mean()),frac10_nnlt=float(rec10[nn<1.1].mean()) if (nn<1.1).any() else np.nan,frac10_nnge=float(rec10[nn>=1.1].mean()) if (nn>=1.1).any() else np.nan,n_nnlt=int((nn<1.1).sum()),med_tf_over_err=float(np.median(tf/np.maximum(err,1e-9)))))
            else:
                ctrl.append(dict(kind=kind,q=q,mag_true=float(mt),n=NT,frac10=float(rec10.mean()),frac5=float(rec5.mean()),frac_abs10=float((np.abs(snr)>=10).mean())))
rows=pd.DataFrame(rows); ctrl=pd.DataFrame(ctrl)
rows.to_csv("work/muse_crowding/catalogue_recovery.csv",index=False); ctrl.to_csv("work/muse_crowding/catalogue_controls.csv",index=False)
print(rows.to_string(index=False)); print("CONTROLS pooled quintile/kind:"); print(ctrl.groupby(["kind","q"]).agg(frac10=("frac10","mean"),frac5=("frac5","mean"),frac_abs10=("frac_abs10","mean")).to_string())
