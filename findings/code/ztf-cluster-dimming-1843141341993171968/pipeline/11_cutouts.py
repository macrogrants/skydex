#!/usr/bin/env python3
"""ZTF science-image cutouts (IRSA IBE) for a candidate: N epochs inside the event and N outside, same field/CCD/filter.
Writes a montage PNG and a small table of aperture sums (target vs. the cutout median) as a pixel-level sanity check.
Usage: 11_cutouts.py <label> <ra> <dec> <t0> <t1> [vet_dir=vet] [n=4]   (needs <vet_dir>/<label>_lc.csv from 08_vet.py)"""
import sys, io, numpy as np, pandas as pd, requests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.io import fits
lab,ra,dec,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); vd=sys.argv[6] if len(sys.argv)>6 else "vet"; N=int(sys.argv[7]) if len(sys.argv)>7 else 4
H={"User-Agent":"astro-research-script/1.0"}
lc=pd.read_csv(f"{vd}/{lab}_lc.csv"); lc=lc[(lc.filtercode=="zr")&(lc.catflags==0)]
oid=lc[(lc.mjd>=t0)&(lc.mjd<=t1)].oid.value_counts().index[0]; lc=lc[lc.oid==oid].sort_values("mjd")
inn=lc[(lc.mjd>=t0)&(lc.mjd<=t1)]; out=lc[(lc.mjd<t0-20)|(lc.mjd>t1+20)]
inn=inn.sort_values("mag",ascending=False).head(N).sort_values("mjd")           # the faintest in-event epochs
out=out.iloc[(out.mjd-(t0+t1)/2).abs().argsort()].head(N).sort_values("mjd")    # the nearest out-of-event epochs
def cut(r):
    ffd=str(int(r.filefracday)); ccd=int(str(r.ccdid),0) if isinstance(r.ccdid,str) else int(r.ccdid); q=int(str(r.qid),0) if isinstance(r.qid,str) else int(r.qid)
    u=(f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ffd[:4]}/{ffd[4:8]}/{ffd[8:]}/ztf_{ffd}_{int(r.field):06d}_{r.filtercode}_c{ccd:02d}_o_q{q}_sciimg.fits"
       f"?center={ra},{dec}&size=45arcsec&gzip=false")
    x=requests.get(u,headers=H,timeout=120); x.raise_for_status(); return fits.getdata(io.BytesIO(x.content)).astype(float)
fig,ax=plt.subplots(2,N,figsize=(2.6*N,5.6),facecolor="#FAFAFA"); rows=[]
for k,(S,nm) in enumerate(((out,"outside event"),(inn,"inside event"))):
    for i,r in enumerate(S.itertuples()):
        a=ax[k,i]; a.set_xticks([]); a.set_yticks([])
        try:
            im=cut(r); bg=np.nanmedian(im); sd=1.4826*np.nanmedian(np.abs(im-bg)); cy,cx=(np.array(im.shape)-1)/2
            yy,xx=np.indices(im.shape); ap=np.hypot(yy-cy,xx-cx)<=4; flux=float(np.nansum(im[ap]-bg))
            a.imshow(im,origin="lower",cmap="gray_r",vmin=bg-2*sd,vmax=bg+25*sd); a.set_title(f"{nm}\nMJD {r.mjd:.2f}  r={r.mag:.2f}",fontsize=7)
            rows.append(dict(where=nm,mjd=r.mjd,mag=r.mag,ap_flux_adu=flux,sky_sigma=sd,limitmag=r.limitmag,magzp=r.magzp,ap_mag=float(r.magzp-2.5*np.log10(flux)) if flux>0 else None))
        except Exception as e: a.set_title("cutout failed",fontsize=7); rows.append(dict(where=nm,mjd=r.mjd,mag=r.mag,error=repr(e)[:80]))
fig.suptitle(f"{lab}: ZTF r science-image cutouts, 45 arcsec, oid {oid}",fontsize=9); fig.tight_layout(); fig.savefig(f"{vd}/{lab}_cutouts.png",dpi=110)
T=pd.DataFrame(rows); T.to_csv(f"{vd}/{lab}_cutouts.csv",index=False); print(T.round(3).to_string())
