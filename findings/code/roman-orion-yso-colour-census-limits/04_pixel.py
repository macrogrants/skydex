import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"./code/muse_orionyso")
import numpy as np, pandas as pd, json
import l2cut
OUT="./work/muse_orionyso"
ix=pd.read_csv("./work/muse_orionvars/orion_exposures_index.csv")
surv=pd.read_csv(os.path.join(OUT,"survivors.csv")).head(60).reset_index(drop=True)
print("pixel top60 excess_sig range",surv.excess_sig.min(),surv.excess_sig.max(),flush=True)
det=pd.read_parquet("./work/irvar/master/orion_det.parquet",columns=["cid","fi","x_psf","y_psf","psf_flux","psf_flux_err","psf_flags"])
det["filt"]=ix.filt.values[det.fi.values]; det["file"]=ix.file.values[det.fi.values]
det["snr"]=det.psf_flux.values/det.psf_flux_err.values
det=det[(det.psf_flags.values==0)&np.isfinite(det.psf_flux.values)&(det.psf_flux.values>0)&(det.snr.values>=5)]
def aper_flux(data,xc,yc):
    h,w=data.shape; yy,xx=np.mgrid[0:h,0:w]; r2=(xx-xc)**2+(yy-yc)**2
    ap=(r2<=16)&np.isfinite(data); ann=(r2>=64)&(r2<=144)&np.isfinite(data)
    if ap.sum()<5 or ann.sum()<20: return np.nan
    return float(np.sum(data[ap]-np.median(data[ann])))
rows=[]; stamps={}
for k,pr in surv.iterrows():
    rec={}
    for filt,lab in [("f106","106"),("f146","146"),("f213","213")]:
        sub=det[(det.cid==pr.cid)&(det.filt==filt)]
        if len(sub)==0: rec[lab]=(np.nan,None); continue
        r=sub.iloc[0]; key=f"roman/public/1083/L2/{r.file}_cal.asdf"
        try:
            cu=l2cut.fetch_cutout(key,float(r.x_psf),float(r.y_psf),half=25,want_dq=False)
            F=aper_flux(cu["data"],float(r.x_psf)-cu["x0"],float(r.y_psf)-cu["y0"])
            # integrated flux: DN/s sum * (MJy/sr per DN/s) * sr/pixel -> MJy -> nJy (x1e9)
            nJy=F*cu["mjy_sr_per_dn_s"]*cu["pixel_area_sr"]*1e15  # MJy->nJy is 1e15; colour differences unaffected by the earlier 1e9 slip
            mag=31.4-2.5*np.log10(nJy) if nJy>0 else np.nan
            rec[lab]=(mag,r.file)
            if filt in ("f106","f213"): stamps.setdefault(int(pr.cid),{})[filt]=cu["data"]
        except Exception as e:
            rec[lab]=(np.nan,f"ERR {str(e)[:100]}")
    pix_col=rec["106"][0]-rec["213"][0] if np.isfinite(rec["106"][0]) and np.isfinite(rec["213"][0]) else np.nan
    cat_col=float(pr.c106_213); ok=bool(np.isfinite(pix_col) and abs(pix_col-cat_col)<=0.40 and pix_col>=0.90)
    rows.append(dict(rank=int(k),cid=int(pr.cid),ra=float(pr.ra),dec=float(pr.dec),cat_c106_213=cat_col,pix_c106_213=pix_col,
                     cat_mag213=float(pr.mag_f213),pix_mag213=rec["213"][0],pix_mag106=rec["106"][0],pix_mag146=rec["146"][0],
                     nearest_master_sep=float(pr.nearest_master_sep),onc_deg=float(pr.onc_deg),disposition=str(pr.disposition),pixel_pass=ok))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT,"pixel_top60.csv"),index=False)
np.savez(os.path.join(OUT,"pixel_stamps_top60.npz"),**{f"{c}_{f}":v[f] for c,v in stamps.items() for f in v})
print("pixel pass",sum(r["pixel_pass"] for r in rows),"of",len(rows)); print("DONE")
