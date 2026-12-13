import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"./code/muse_m13apclass")
import numpy as np, pandas as pd
from calcut import fetch_cutout
ROOT="."; RES=ROOT+"/work/muse_m13apclass/results"
try:
    F=pd.read_csv(RES+"/headline.csv")
except Exception:
    F=pd.DataFrame()
print("headline rows:",len(F),flush=True)
samp=F.head(12).copy()
def aper_stats(cut):
    data=cut["data"].astype(float)*cut["njy_per_dn"]; S=data.shape[0]; c=S//2
    yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-c,yy-c)
    border=np.median(np.concatenate([data[:3,:].ravel(),data[-3:,:].ravel(),data[:,:3].ravel(),data[:,-3:].ravel()]))
    d=data-border
    def ap(rad): return float(np.nansum(np.where(rr<=rad,d,0)))
    a2,a4,a6=ap(2),ap(4),ap(6)
    m=rr<=3; w=np.where(m,np.clip(d,0,None),0); tot=w.sum()
    cx=float((w*xx).sum()/tot-c) if tot>0 else np.nan; cy=float((w*yy).sum()/tot-c) if tot>0 else np.nan
    pk=np.unravel_index(np.nanargmax(np.where(rr<=4,d,-np.inf)),d.shape); peak_off=float(np.hypot(pk[1]-c,pk[0]-c))
    return dict(bg=float(border),aper2=a2,aper4=a4,aper6=a6,growth=a6/a2 if a2>0 else np.nan,centroid_off_pix=float(np.hypot(cx,cy)),peak_off_pix=peak_off)
prows=[]
for _,r in samp.iterrows():
    det=str(r.roman_det); sid=int(r.roman_sid)
    try:
        ref=pd.read_parquet(f"{ROOT}/work/m13/lc/{det}_d1_ref.parquet")
        rr=ref[ref.sid==sid]
        if len(rr)==0: prows.append(dict(pool_rank=int(r.pool_rank),det=det,sid=sid,status="no_ref_row")); continue
        rr=rr.iloc[0]; xc,yc=float(rr.x_psf),float(rr.y_psf)
        expfile=pd.read_csv(f"{ROOT}/work/m13/lc/{det}_d1_exposures.csv")
        exp=expfile.exp.values[100] if len(expfile)>100 else expfile.exp.values[0]
        cut=fetch_cutout(exp,det,xc,yc,half=15,want_dq=False); stats=aper_stats(cut)
        comp=ref[(ref.psf_flux>2e4)&(ref.psf_flux<3e5)&(ref.nn_distance>5)].head(200)
        growths=[]
        for _,cr in comp.iterrows():
            if abs(cr.x_psf-xc)<40 and abs(cr.y_psf-yc)<40: continue
            try:
                cc=fetch_cutout(exp,det,float(cr.x_psf),float(cr.y_psf),half=15,want_dq=False); growths.append(aper_stats(cc)["growth"])
            except Exception: pass
            if len(growths)>=3: break
        gmed=float(np.nanmedian(growths)) if growths else np.nan
        dd=np.hypot(ref.x_psf.values-xc,ref.y_psf.values-yc); near=ref[dd<6]
        near2=near[np.hypot(near.x_psf.values-xc,near.y_psf.values-yc)>0.5]
        bright_flux=float(near2.psf_flux.max()) if len(near2) else 0.0
        latent_est=1.2e-4*bright_flux; lat_frac=latent_est/stats["aper4"] if stats["aper4"]>0 else np.nan
        pix_pass=bool(stats["centroid_off_pix"]<2.7 and stats["peak_off_pix"]<=2.5 and np.isfinite(gmed) and abs(stats["growth"]/gmed-1)<0.35 and stats["aper4"]>0)
        prows.append(dict(pool_rank=int(r.pool_rank),source_id=str(r.source_id),det=det,sid=sid,exp=str(exp),status="ok",**stats,growth_comp_med=gmed,latent_bright_flux=bright_flux,latent_est_njy=latent_est,latent_frac=lat_frac,pix_pass=pix_pass))
        print(prows[-1],flush=True)
    except Exception as e:
        prows.append(dict(pool_rank=int(r.pool_rank) if "pool_rank" in r else np.nan,source_id=str(r.source_id),det=det,sid=sid,status=f"fail {e!r}"[:160])); print(prows[-1],flush=True)
PR=pd.DataFrame(prows); PR.to_csv(RES+"/pixel_headline.csv",index=False)
print("PIXEL DONE",PR.status.value_counts().to_dict() if len(PR) else "empty","pass",int(PR.pix_pass.fillna(False).sum()) if "pix_pass" in PR and len(PR) else 0,flush=True)
