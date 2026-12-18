import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","muse_m13apclass"))
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec")
try:
    C=pd.read_csv(os.path.join(W,"claimed_nonoverlap.csv"),low_memory=False).sort_values("roman_mag_f146").head(5)
except Exception:
    C=pd.DataFrame()
print("pixel candidates",len(C),flush=True)
def stats(cut):
    data=cut["data"].astype(float)*cut["njy_per_dn"]; S=data.shape[0]; c=S//2
    yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-c,yy-c)
    border=np.median(np.concatenate([data[:3,:].ravel(),data[-3:,:].ravel(),data[:,:3].ravel(),data[:,-3:].ravel()]))
    d=data-border
    def ap(rad): return float(np.nansum(np.where(rr<=rad,d,0)))
    a2,a4,a6=ap(2),ap(4),ap(6)
    m=rr<=3; w=np.where(m,np.clip(d,0,None),0); tot=w.sum()
    cx=float((w*xx).sum()/tot-c) if tot>0 else np.nan; cy=float((w*yy).sum()/tot-c) if tot>0 else np.nan
    pk=np.unravel_index(np.nanargmax(np.where(rr<=4,d,-np.inf)),d.shape)
    return dict(bg=float(border),aper2=a2,aper4=a4,aper6=a6,growth=(a6/a2 if a2>0 else np.nan),
                centroid_off_pix=float(np.hypot(cx,cy)),peak_off_pix=float(np.hypot(pk[1]-c,pk[0]-c)))
rows=[]
try:
    from calcut import fetch_cutout
    have=True
except Exception as e:
    have=False; print("calcut import fail",e,flush=True)
for _,r in C.iterrows():
    base=dict(source_id=str(r.source_id),roman_sid=(int(r.roman_sid) if np.isfinite(r.get("roman_sid",np.nan)) else None),
              det=str(r.roman_det),z=float(r.z) if np.isfinite(r.get("z",np.nan)) else None)
    if not have:
        rows.append({**base,"status":"PIXEL_NOT_CHECKED"}); continue
    det=str(r.roman_det); sid=int(r.roman_sid)
    try:
        ref=pd.read_parquet(f"{ROOT}/work/m13/lc/{det}_d1_ref.parquet")
        rr=ref[ref.sid==sid]
        if len(rr)==0: rows.append({**base,"status":"no_ref_row"}); continue
        rr=rr.iloc[0]; xc,yc=float(rr.x_psf),float(rr.y_psf)
        expfile=pd.read_csv(f"{ROOT}/work/m13/lc/{det}_d1_exposures.csv")
        exp=expfile.exp.values[100] if len(expfile)>100 else expfile.exp.values[0]
        cut=fetch_cutout(exp,det,xc,yc,half=15,want_dq=False); st=stats(cut)
        comp=ref[(ref.psf_flux>2e4)&(ref.psf_flux<3e5)&(ref.nn_distance>5)].head(200); growths=[]
        for _,cr in comp.iterrows():
            if abs(cr.x_psf-xc)<40 and abs(cr.y_psf-yc)<40: continue
            try: growths.append(stats(fetch_cutout(exp,det,float(cr.x_psf),float(cr.y_psf),half=15,want_dq=False))["growth"])
            except Exception: pass
            if len(growths)>=3: break
        gmed=float(np.nanmedian(growths)) if growths else np.nan
        dd=np.hypot(ref.x_psf.values-xc,ref.y_psf.values-yc); near2=ref[(dd<6)&(dd>0.5)]
        bright=float(near2.psf_flux.max()) if len(near2) else 0.0
        lat_frac=(1.2e-4*bright/st["aper4"]) if st["aper4"]>0 else np.nan
        pix=bool(st["centroid_off_pix"]<2.7 and st["peak_off_pix"]<=2.5 and np.isfinite(gmed) and abs(st["growth"]/gmed-1)<0.35 and st["aper4"]>0)
        rows.append({**base,"status":"ok","exp":str(exp),**st,"growth_comp_med":gmed,"latent_frac":lat_frac,"pixel_pass":pix})
        print(rows[-1],flush=True)
    except Exception as e:
        rows.append({**base,"status":f"PIXEL_NOT_CHECKED {e!r}"[:180]}); print(rows[-1],flush=True)
PR=pd.DataFrame(rows); PR.to_csv(os.path.join(W,"pixel_claimed.csv"),index=False)
summ={"n_pixel_attempted":int(len(PR)),"n_pixel_pass":int(PR.pixel_pass.fillna(False).sum()) if "pixel_pass" in PR and len(PR) else 0,
      "statuses":(PR.status.value_counts().to_dict() if len(PR) else {})}
json.dump(summ,open(os.path.join(W,"pixel_summary.json"),"w"),indent=1,default=str)
print(json.dumps(summ,indent=1,default=str),flush=True)
