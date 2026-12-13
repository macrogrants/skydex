import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel check (Roman L3 F158 coadd stamps) for the 5 brightest list-C novelty candidates (frozen RULES).
# Pattern adapted from code/muse_photoz/03_pixel.py (read-only parent). Stamps are quantified from
# range-read coadds; arrays deleted after use, only a small montage retained in work/.
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaia4spec")
C=pd.read_csv(os.path.join(W,"listC_with_roman.csv"),low_memory=False)
sub=C[C.novelty_pass==True].sort_values("roman_m_f158").head(5).reset_index(drop=True)
S=pd.read_parquet(os.path.join(ROOT,"work/muse_photoz/sample_photoz.parquet"))
S=S.set_index("sid")
meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(os.path.join(ROOT,"work/highz/cat/1084/meta_*.csv"))],ignore_index=True)
meta["mjd"]=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
def l3key(cell,t0):
    m=meta[(meta.cell==cell)&(meta.filt=="f158")]
    if not len(m): return None,None
    i=int(np.argmin(np.abs(m.mjd.values-t0))) if np.isfinite(t0) else int(np.argmax(m.exptime.values))
    row=m.iloc[i]; return row.key.replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf"),row.visit
def stats(s):
    if s.size==0 or not np.isfinite(s).any(): return (np.nan,np.nan,np.nan)
    cy,cx=np.array(s.shape)//2; sub=s[max(cy-3,0):cy+4,max(cx-3,0):cx+4]
    if not np.isfinite(sub).any(): return (np.nan,np.nan,np.nan)
    iy,ix=np.unravel_index(np.nanargmax(sub),sub.shape); off=float(np.hypot(iy+max(cy-3,0)-cy,ix+max(cx-3,0)-cx))
    yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]; rr=np.hypot(yy-cy,xx-cx)
    bg=float(np.nanmedian(s[(rr>15)&(rr<=25)])) if s.size>800 else 0.0
    noise=float(1.4826*np.nanmedian(np.abs(s[(rr>10)&(rr<=25)]-bg))) if s.size>800 else np.nan
    ap=float(np.nansum(s[rr<=5])); apsnr=(ap-bg*np.sum(rr<=5))/(noise*np.sqrt(np.sum(rr<=5))) if noise and np.isfinite(noise) and noise>0 else np.nan
    return off,ap,apsnr
rows=[]; panels=[]
for k,r in sub.iterrows():
    sid=int(r.roman_sid); srow=S.loc[sid]
    key,visit=l3key(str(srow.cell),float(srow.t0_f158))
    print(k,"sid",sid,"cell",srow.cell,"key",key,flush=True)
    if key is None:
        rows.append(dict(source_id=str(r.source_id),roman_sid=sid,verdict="AMBIGUOUS",note="no L3 F158 meta row",single_visit=bool(srow.single_visit))); continue
    try:
        d=l3io.fetch_raw(key,"data"); a=l3io.decode(d); del d
    except Exception as e:
        rows.append(dict(source_id=str(r.source_id),roman_sid=sid,verdict="AMBIGUOUS",note=f"fetch failed: {e}",single_visit=bool(srow.single_visit))); continue
    x,y=int(round(float(srow.x))),int(round(float(srow.y))); H=61
    stamp=a[max(y-H//2,0):y+H//2+1, max(x-H//2,0):x+H//2+1]
    off,ap,apsnr=stats(stamp)
    verdict="PASS-CENTRED" if (np.isfinite(off) and off<=3 and np.isfinite(apsnr) and apsnr>=5) else "FAIL"
    rows.append(dict(source_id=str(r.source_id),ra=float(r.ra),dec=float(r.dec),z=float(r.z),roman_sid=sid,roman_m_f158=float(r.roman_m_f158),cell=str(srow.cell),visit=str(visit),peak_offset_px=round(float(off),2) if np.isfinite(off) else np.nan,aperture_snr_r5=round(float(apsnr),2) if np.isfinite(apsnr) else np.nan,single_visit=bool(srow.single_visit),ncov_f158=float(srow.ncov_f158),verdict=verdict))
    panels.append((r,stamp.copy(),verdict))
    del a
R=pd.DataFrame(rows); R.to_csv(os.path.join(W,"pixel_C5.csv"),index=False)
fig,axes=plt.subplots(1,len(panels),figsize=(3*len(panels),3.2)); axes=np.atleast_1d(axes)
for ax,(r,s,v) in zip(axes,panels):
    vv=np.nanpercentile(s,[1,99.5]); ax.imshow(s,vmin=vv[0],vmax=vv[1],cmap="viridis",origin="lower")
    ax.plot([s.shape[1]/2],[s.shape[0]/2],"r+",ms=10); ax.set_title(f"z={float(r.z):.2f} m158={float(r.roman_m_f158):.1f}\n{v}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(os.path.join(W,"pixel_C_montage.png"),dpi=110); plt.close(fig)
lines=["PIXEL CHECK list-C novelty subset (5 brightest of 10 by Roman F158 mag; truncation per frozen RULES):",
 "Quantitative centred-source test on Roman L3 F158 coadd stamps (61px, range-read; arrays deleted after use): PASS-CENTRED = peak within 3px of centre in 7x7px core and r=5px aperture S/N>=5 (photoz-wave criteria)."]
for _,r in R.iterrows(): lines.append(f" {r.to_dict()}")
lines.append("Latent-image test: NOT RUN for any of the five in this search. Rows with single_visit=True in the parent photoz sample (see pixel_C.csv) therefore remain pixel-present candidates with latent NOT CHECKED, not fully claim-ready single-date sources; multi-visit rows rest on stacked catalogues.")
lines.append("Montage: work pixel_C_montage.png (not staged in entry unless coordinator chooses).")
with open(os.path.join(W,"listC_summary.txt"),"a") as f: f.write("\n".join(lines)+"\n")
print("\n".join(lines))
