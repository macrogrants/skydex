import os, sys, json, glob
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"./code/muse_orionvars")
import numpy as np, pandas as pd
import l2cut
OUT="./work/muse_orionvars"; W="./work/irvar"
ix=pd.read_csv(os.path.join(OUT,"orion_exposures_index.csv"))
pas=pd.read_csv(os.path.join(OUT,"passers.csv"))
pas["ratio"]=pas.dm_range/pas.sigma_pair
top=pas.sort_values("ratio",ascending=False).head(50).reset_index(drop=True)
print("top50 ratio range",top.ratio.min(),top.ratio.max()); print(top[["cid","filt","n","medmag","dm_range","sigma_pair","ratio","has1028","red_subset"]].head(15).to_string())
det=pd.read_parquet(os.path.join(W,"master","orion_det.parquet"),columns=["cid","fi","ra","dec","x_psf","y_psf","psf_flux","psf_flux_err","psf_flags","image_flags"])
det["filt"]=ix.filt.values[det.fi.values]; det["file1083"]=ix.file.values[det.fi.values]
det["snr"]=det.psf_flux.values/det.psf_flux_err.values
det["usable"]=(det.psf_flags.values==0)&np.isfinite(det.psf_flux.values)&(det.psf_flux.values>0)&(det.snr.values>=5)
# 1028 det rows matched by position to passer positions (load per file once, cache rows near top50 positions)
top_xy=list(zip(top.ra.values,top.dec.values))
d1028=[]
for fn in sorted(glob.glob(os.path.join(OUT,"l4_1028","*.parquet"))):
    stem=os.path.basename(fn)[:-len(".parquet")]
    t=pd.read_parquet(fn,columns=["ra_psf","dec_psf","x_psf","y_psf","psf_flux","psf_flux_err","psf_flags","image_flags"])
    t["file1028"]=stem; t["fi"]=2161 if "0001002" in stem else 2160; t["filt"]="f146"
    t["snr"]=t.psf_flux.values/t.psf_flux_err.values
    t["usable"]=(t.psf_flags.values==0)&np.isfinite(t.psf_flux.values)&(t.psf_flux.values>0)&(t.snr.values>=5)
    d1028.append(t)
d1028=pd.concat(d1028,ignore_index=True)
def aper_flux(data,xc,yc):
    h,w=data.shape
    yy,xx=np.mgrid[0:h,0:w]
    r2=(xx-xc)**2+(yy-yc)**2
    ap=(r2<=16)&np.isfinite(data)
    ann=(r2>=64)&(r2<=144)&np.isfinite(data)
    if ap.sum()<5 or ann.sum()<20: return np.nan
    bg=np.median(data[ann])
    return float(np.sum(data[ap]-bg))
rows=[]; detrows=[]
for k,pr in top.iterrows():
    sub=det[(det.cid==pr.cid)&(det.filt==pr.filt)&det.usable]
    recs=[]
    for _,r in sub.iterrows():
        recs.append(dict(fi=int(r.fi),file=r.file1083,x=float(r.x_psf),y=float(r.y_psf),prog=1083,catmag=31.4-2.5*np.log10(r.psf_flux)))
    if pr.filt=="f146":
        sep=np.hypot((d1028.ra_psf.values-pr["ra"])*np.cos(np.radians(pr["dec"]))*3600,(d1028.dec_psf.values-pr["dec"])*3600)
        s2=d1028[(sep<=0.3)&d1028.usable]
        for _,r in s2.iterrows():
            recs.append(dict(fi=int(r.fi),file=r.file1028,x=float(r.x_psf),y=float(r.y_psf),prog=1028,catmag=31.4-2.5*np.log10(r.psf_flux)))
    fluxes=[]
    for rec in recs:
        stem=rec['file'][:-4] if rec['file'].endswith("_cat") else rec['file']
        key=f"roman/public/{rec['prog']}/L2/{stem}_cal.asdf"
        try:
            cu=l2cut.fetch_cutout(key,rec["x"],rec["y"],half=25,want_dq=False)
            xc=rec["x"]-cu["x0"]; yc=rec["y"]-cu["y0"]
            F=aper_flux(cu["data"],xc,yc)
        except Exception as e:
            F=np.nan; rec["err"]=str(e)[:120]
        rec["pixflux"]=F; fluxes.append(F)
        detrows.append(dict(rank=k,cid=int(pr.cid),filt=pr.filt,**rec))
    fluxes=np.array([f for f in fluxes if np.isfinite(f) and f>0])
    dm_pix=float(-2.5*np.log10(fluxes.min()/fluxes.max())) if len(fluxes)>=2 else np.nan
    ok=bool(np.isfinite(dm_pix) and abs(dm_pix-float(pr.dm_range))<=0.3)
    rows.append(dict(rank=k,cid=int(pr.cid),filt=pr.filt,ra=float(pr["ra"]),dec=float(pr["dec"]),n_cat=int(pr.n),dm_cat=float(pr.dm_range),sigma_pair=float(pr.sigma_pair),ratio=float(pr.ratio),medmag=float(pr.medmag),has1028=bool(pr.has1028),red_subset=bool(pr.red_subset),n_pix=int(len(fluxes)),dm_pix=dm_pix,pixel_pass=ok))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT,"pixel_top50.csv"),index=False)
pd.DataFrame(detrows).to_csv(os.path.join(OUT,"pixel_dets.csv"),index=False)
print("pixel pass",sum(r["pixel_pass"] for r in rows),"of",len(rows))
print("DONE")
