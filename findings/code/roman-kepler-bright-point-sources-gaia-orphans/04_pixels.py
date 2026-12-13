import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel vetting (RULES frozen cap): L2 cal stamp at best_exp/best_det per
# finalist, grouped by exposure/detector, cal held in memory only.
# Adapted from muse_kepgaia4new/05_pixels.py pattern (read-only).
import io, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from PIL import Image, ImageDraw
import asdf
from scipy.ndimage import map_coordinates

UA={"User-Agent":"keporphanx/1.0"}
OUT="work/muse_keporphanx"
sel=pd.read_csv(f"{OUT}/finalists_pixel.csv")
outdir=f"{OUT}/pixel"; os.makedirs(outdir,exist_ok=True)
NPIX=256; FOV=12.0; sc=FOV/NPIX

def stretch(img):
    v=img[np.isfinite(img)]
    if len(v)==0 or np.nanstd(v)==0: return np.zeros(img.shape,np.uint8)
    lo=np.percentile(v,30); s=1.4826*np.nanmedian(np.abs(v-np.nanmedian(v)))
    z=np.arcsinh((img-lo)/(2*max(s,1e-9)))/np.arcsinh(40)
    return (255*np.clip(np.nan_to_num(z,nan=0),0,1)).astype(np.uint8)
def wcentroid(img,x,y,sig=2.0,it=15):
    Y,X=np.mgrid[0:img.shape[0],0:img.shape[1]]
    for _ in range(it):
        w=np.exp(-0.5*((X-x)**2+(Y-y)**2)/sig**2)*img; s=w.sum()
        if not np.isfinite(s) or s<=0: return np.nan,np.nan
        nx=x+2*((w*(X-x)).sum()/s); ny=y+2*((w*(Y-y)).sum()/s)
        if np.hypot(nx-x,ny-y)<1e-3: return nx,ny
        x,y=nx,ny
    return x,y

rows=[]
sel["best_exp"]=sel.best_exp.astype(str)
for exp,grp in sel.groupby("best_exp"):
    for det in sorted(grp.best_det.unique()):
        g=grp[grp.best_det==det]
        key=f"roman/public/1087/L2/{exp}_wfi{int(det):02d}_f146_cal.asdf"
        print("fetch",key,flush=True)
        try:
            rq=requests.get("https://stpubdata.s3.amazonaws.com/"+key,headers=UA,timeout=900)
            rq.raise_for_status()
        except Exception as e:
            for _,r in g.iterrows(): rows.append(dict(rid=int(r.rid),status="FETCH_FAILED",detail=repr(e)[:200]))
            continue
        with asdf.open(io.BytesIO(rq.content)) as af:
            R0=af["roman"]; img=np.asarray(R0["data"],dtype=float); w=R0["meta"]["wcs"]
        del rq
        for _,r in g.iterrows():
            ra,dec=float(r.ra),float(r.dec)
            jj,ii=np.mgrid[0:NPIX,0:NPIX]
            xi=-(ii-NPIX/2+0.5)*sc; eta=-(jj-NPIX/2+0.5)*sc
            dec0=np.radians(dec)
            ra_g=ra+xi/3600.0/np.cos(dec0); dec_g=dec+eta/3600.0
            px,py=w.invert(ra_g,dec_g)
            stamp=map_coordinates(np.nan_to_num(img),[np.asarray(py),np.asarray(px)],order=1,cval=np.nan)
            bg=np.nanmedian(stamp); im0=np.nan_to_num(stamp-bg)
            cx,cy=wcentroid(im0,NPIX/2-0.5,NPIX/2-0.5)
            off_px=float(np.hypot(cx-(NPIX/2-0.5),cy-(NPIX/2-0.5))) if np.isfinite(cx) else np.nan
            # peak offset from centre (artefact guard) and stamp stats
            pk=np.unravel_index(np.nanargmax(im0), im0.shape)
            pkoff=float(np.hypot(pk[1]-(NPIX/2-0.5), pk[0]-(NPIX/2-0.5)))
            verdict="PASS" if (np.isfinite(off_px) and off_px<2.0 and pkoff<12) else "FAIL"
            fn=f"{outdir}/rid{int(r.rid)}_f146.png"
            im=Image.fromarray(stretch(stamp)).convert("RGB"); d=ImageDraw.Draw(im)
            c=NPIX/2-0.5; gl=0.9/sc; gw=0.25/sc
            for (dx,dy) in [(1,0),(-1,0)]: d.line([c+dx*gw,c+dy*gw,c+dx*(gw+gl),c+dy*(gw+gl)],fill=(0,220,255),width=2)
            for (dx,dy) in [(0,1),(0,-1)]: d.line([c+dx*gw,c+dy*gw,c+dx*(gw+gl),c+dy*(gw+gl)],fill=(0,220,255),width=2)
            q=92
            while True:
                b=io.BytesIO(); im.save(b,"PNG",compress_level=6)
                if b.tell()<=150000 or q<=40: break
                q-=10
            open(fn,"wb").write(b.getvalue())
            rows.append(dict(rid=int(r.rid),ra=ra,dec=dec,mag=float(r.mag),exp=exp,det=int(det),stamp=fn,
                             centroid_off_px=off_px,peak_off_px=pkoff,verdict=verdict,
                             n_dates=int(r.n_dates),n_det=int(r.n_det),detail=f"bytes {b.tell()}"))
            print(int(r.rid),verdict,off_px,pkoff,flush=True)
        del img
pd.DataFrame(rows).to_csv(f"{OUT}/pixel_log.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False)); print("DONE")
