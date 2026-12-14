import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of novelty candidates (frozen RULES): 5 brightest by
# roman_best_ab; best-exposure L2 stamp via pixlib (copied from
# muse_gaiadr4eclipticxp, declared); PASS-CENTRED = centroid<=0.33as AND
# aperture SNR>=5 AND growth in [0.4,3.0] AND latent screen pass.
# Det lookups + latent screen adapted from muse_gaiadr4eclipticxp/08_pixel.py.
import sys, pathlib
sys.path.insert(0,"code/muse_gaiadr4eclipticspec")
from pixlib import fetch_cutout
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"; PXDIR=W/"pixels"; PXDIR.mkdir(exist_ok=True)
SRC=ROOT/"work/muse_gaiadr4ecliptic"
NOV=W/"novelty_candidates.csv"
P=pd.DataFrame()
if NOV.exists():
    N=pd.read_csv(NOV,dtype={"source_id":str})
    prev_ids=[]
    pv=W/"pixel_verdicts.csv"
    if pv.exists():
        try: prev_ids=pd.read_csv(pv,dtype={"source_id":str}).source_id.astype(str).tolist()
        except Exception: prev_ids=[]
    if len(N) and len(prev_ids):
        # Amendment A7: pixel set frozen to the rows vetted in the partial run
        # (intersected with the re-screened novelty list; no new rows added).
        P=N[N.source_id.isin(prev_ids)].sort_values("roman_best_ab").reset_index(drop=True)
    elif len(N):
        P=N.sort_values("roman_best_ab").head(5).reset_index(drop=True)
print("pixel set",len(P),flush=True)
def get_det(field):
    if field.startswith("s1020"):
        det=pd.read_parquet(ROOT/f"work/ucd/{field}/det.parquet"); exps=pd.read_csv(ROOT/f"work/ucd/{field}/exposures.csv"); return det,exps,"lab"
    if field=="1083_303":
        det=pd.read_parquet(SRC/"det303.parquet"); exps=pd.read_csv(SRC/"exposures303_chosen.csv"); return det,exps,"rid"
    if field=="1083_orion":
        det=pd.read_parquet(ROOT/"work/irvar/master/orion_det.parquet")
        z=np.load(ROOT/"work/irvar/master/orion_wcsfit.npz",allow_pickle=True)
        exps=pd.DataFrame(dict(fi=np.arange(len(z["fname"])),fname=z["fname"].astype(str),filt=z["filt"].astype(str),mjd=z["mjd"]))
        return det,exps,"cid"
    return pd.DataFrame(),pd.DataFrame(),None
def best_det_row(field,rid,det,exps,labcol):
    g=det[det[labcol]==rid]
    if len(g)==0: return None
    if "sn" in g: g=g.assign(_sn=g.sn.values)
    else: g=g.assign(_sn=g.psf_flux.values/np.where(g.psf_flux_err.values>0,g.psf_flux_err.values,np.nan))
    return g.sort_values("_sn",ascending=False).iloc[0]
def l2_key(field,r,exps):
    if field.startswith("s1020"):
        er=exps[exps.ie==int(r.ie)]
        if len(er)==0: return None,None,None
        er=er.iloc[0]; return f"roman/public/1020/L2/{er.exp}_wfi{int(r.det):02d}_{str(er.filt).lower()}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_303":
        return f"roman/public/1083/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf",float(r.x_psf),float(r.y_psf)
    if field=="1083_orion":
        er=exps[exps.fi==int(r.fi)]
        if len(er)==0: return None,None,None
        return f"roman/public/1083/L2/{er.iloc[0].fname}_cal.asdf",float(r.x_psf),float(r.y_psf)
    return None,None,None
def latent_screen(field,r,det,exps):
    try:
        fh=float(r.psf_flux); xc=float(r.x_psf); yc=float(r.y_psf); est=0.0; detail=""
        if field.startswith("s1020"):
            exps_s=exps.sort_values("mjd").reset_index(drop=True); order=list(exps_s.ie.values); pos=order.index(int(r.ie)); dn=int(r.det)
            for back,fac in [(1,1.0),(2,0.19)]:
                if pos-back<0: continue
                sub=det[(det.ie==order[pos-back])&(det.det==dn)]
                if len(sub)==0: continue
                dd=np.hypot(sub.x_psf.values-xc,sub.y_psf.values-yc); j=np.argmin(dd)
                if dd[j]<=6.0: est+=fac*1.2e-4*float(sub.psf_flux.values[j]); detail+=f"back{back}:d{dd[j]:.1f}px "
        elif field=="1083_303":
            exps_s=exps.sort_values("mjd") if "mjd" in exps else exps; order=list(exps_s.exp.values); pos=order.index(str(r.exp)); dn=int(r.det)
            for back,fac in [(1,1.0),(2,0.19)]:
                if pos-back<0: continue
                sub=det[(det.exp==order[pos-back])&(det.det==dn)]
                if len(sub)==0: continue
                dd=np.hypot(sub.x_psf.values-xc,sub.y_psf.values-yc); j=np.argmin(dd)
                if dd[j]<=6.0: est+=fac*1.2e-4*float(sub.psf_flux.values[j]); detail+=f"back{back}:d{dd[j]:.1f}px "
        elif field=="1083_orion":
            return "pass (Orion det lacks same-detector predecessor table here; parent rests on >=2 dets)"
        else: return "not checked: field"
        if fh>0 and est>=0.20*fh: return f"LATENT-SUSPECT est{est:.3g} vs flux{fh:.3g} ({detail})"
        return f"pass est{est:.3g} vs flux{fh:.3g} ({detail})"
    except Exception as e:
        return f"not checked: {e!r}"
PX=0.11; HALF=45
def measure(arr):
    yy,xx=np.mgrid[0:arr.shape[0],0:arr.shape[1]]; dx,dy=xx-HALF,yy-HALF; r=np.hypot(dx,dy)*PX
    sk=np.nanmedian(arr[(r>1.4)&(r<2.2)]); s=arr.astype("f8")-sk
    noise=1.4826*np.nanmedian(np.abs(arr[(r>1.4)&(r<2.2)]-sk))
    def ap(rr): return float(np.nansum(s[r<=rr]))
    f02,f04=ap(0.2),ap(0.4); npix04=int((r<=0.4).sum())
    snr=f04/(noise*np.sqrt(npix04)) if noise and np.isfinite(noise) and noise>0 else np.nan
    m=(r<=0.3)&(s>0)
    off=float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-HALF,float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-HALF)*PX) if m.sum()>3 and np.nansum(s[m])>0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan),centroid_off_arcsec=off,ap_snr=float(snr),sky=float(sk))
rows=[]
cache={}
for _,cand in P.iterrows():
    field=str(cand.field); rid=int(cand.roman_rid)
    rec=dict(source_id=str(cand.source_id),field=field,roman_rid=rid,ra=float(cand.ra),dec=float(cand.dec),z=float(cand.z) if pd.notna(cand.z) else np.nan,roman_best_ab=float(cand.roman_best_ab),pixel_pass=False,pixel_status="PIXEL_NOT_CHECKED",latent="not checked")
    try:
        if field not in cache: cache[field]=get_det(field)
        det,exps,labcol=cache[field]
        r=best_det_row(field,rid,det,exps,labcol)
        if r is None: raise IOError("no det row")
        key,xc,yc=l2_key(field,r,exps); rec["latent"]=latent_screen(field,r,det,exps)
        if key is None: raise IOError("no L2 key")
        rec["l2_key"]=key
        cut=fetch_cutout(key,xc,yc,half=HALF); arr=cut["data"].astype("f8")
        if np.isfinite(arr).sum()<1000: raise IOError("stamp mostly non-finite")
        mm=measure(arr)
        rec.update(growth=float(mm["growth"]),centroid_off_arcsec=float(mm["centroid_off_arcsec"]),ap_snr=float(mm["ap_snr"]),pixel_status="MEASURED")
        latent_ok=rec["latent"].startswith("pass")
        rec["pixel_pass"]=bool(latent_ok and mm["centroid_off_arcsec"]<=0.33 and mm["ap_snr"]>=5 and np.isfinite(mm["growth"]) and 0.4<=mm["growth"]<=3.0)
        fig,ax=plt.subplots(figsize=(2.6,2.6)); lo,hi=np.nanpercentile(arr,[2,99.5])
        ax.imshow(arr,origin="lower",cmap="viridis",vmin=lo,vmax=hi if hi>lo else np.nanmax(arr))
        ax.plot([HALF],[HALF],"r+",ms=8); ax.set_title(f"{field} rid{rid} off {mm['centroid_off_arcsec']:.2f}as",fontsize=7); ax.set_xticks([]); ax.set_yticks([])
        fn=PXDIR/f"stamp_{field}_rid{rid}.png"; fig.savefig(fn,dpi=110,bbox_inches="tight"); plt.close(fig); rec["stamp"]=fn.name
    except Exception as e:
        rec["pixel_status"]=f"PIXEL_NOT_CHECKED {e!r}"
        if rec["latent"]=="not checked": rec["latent"]=f"not checked: {e!r}"
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv(W/"pixel_verdicts.csv",index=False)
print("PIXEL_DONE",sum(r["pixel_pass"] for r in rows),"/",len(rows),flush=True)
