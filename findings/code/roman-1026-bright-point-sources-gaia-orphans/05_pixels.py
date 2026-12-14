import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel vetting (RULES frozen cap): L2 cal stamp from the SAME single
# exposure (r0102601001001001001_0001) per finalist, grouped by detector,
# cal held in memory only, deleted after use. Stamp is centred on the
# catalogue pixel position (x_psf, y_psf) in the cal image: this host's
# asdf/gwcs versions do not convert the files' gwcs tags (recorded in
# HANDOFF), and the catalogue position is the pipeline's WCS position, so
# a pixel cutout at (x_psf,y_psf) needs no WCS evaluation. ~111x111 px
# (~12arcsec at 0.11as/px), resampled x2 for viewing. Same-exposure stamp
# only; no latent/multi-epoch claim.
import io, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from PIL import Image, ImageDraw
import asdf
from scipy.ndimage import map_coordinates

UA={"User-Agent":"muse1026orphan/1.0"}
OUT="work/muse_1026orphan"; sel=pd.read_csv(f"{OUT}/finalists_pixel.csv")
outdir=f"{OUT}/pixel"; os.makedirs(outdir,exist_ok=True)
NPIX=256; FOV=12.0; sc=FOV/NPIX; EXP="r0102601001001001001_0001"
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
for det,grp in sel.groupby("det"):
    key=f"roman/public/1026/L2/{EXP}_wfi{int(det):02d}_f146_cal.asdf"
    print("fetch",key,flush=True)
    try:
        rq=requests.get("https://stpubdata.s3.amazonaws.com/"+key,headers=UA,timeout=900); rq.raise_for_status()
    except Exception as e:
        for _,r in grp.iterrows(): rows.append(dict(rid=int(r.rid),status="FETCH_FAILED",detail=repr(e)[:200]))
        continue
    with asdf.open(io.BytesIO(rq.content)) as af:
        R0=af["roman"]; img=np.asarray(R0["data"],dtype=float)
    del rq
    HW=55  # half-width px, ~12arcsec field
    for _,r in grp.iterrows():
        ra,dec=float(r.ra),float(r.dec)
        jj,ii=np.mgrid[0:2*HW+1,0:2*HW+1]
        px=float(r.x_psf)+(ii-HW); py=float(r.y_psf)-(jj-HW)
        stamp=map_coordinates(np.nan_to_num(img),[py,px],order=1,cval=np.nan)
        stamp=np.flipud(stamp)  # display north-up-ish; centroid math below uses flipped centre
        bg=np.nanmedian(stamp); im0=np.nan_to_num(stamp-bg)
        C0=float(HW)
        cx,cy=wcentroid(im0,C0,C0)
        off_px=float(np.hypot(cx-C0,cy-C0)) if np.isfinite(cx) else np.nan
        pk=np.unravel_index(np.nanargmax(im0),im0.shape)
        pkoff=float(np.hypot(pk[1]-C0,pk[0]-C0))
        verdict="PASS" if (np.isfinite(off_px) and off_px<2.0 and pkoff<12) else "FAIL"
        fn=f"{outdir}/rid{int(r.rid)}_f146.png"
        im=Image.fromarray(stretch(stamp)).convert("RGB").resize((NPIX,NPIX),Image.BILINEAR); d=ImageDraw.Draw(im)
        c=NPIX/2-0.5; gl=18; gw=6
        for (dx,dy) in [(1,0),(-1,0)]: d.line([c+dx*gw,c+dy*gw,c+dx*(gw+gl),c+dy*(gw+gl)],fill=(0,220,255),width=2)
        for (dx,dy) in [(0,1),(0,-1)]: d.line([c+dx*gw,c+dy*gw,c+dx*(gw+gl),c+dy*(gw+gl)],fill=(0,220,255),width=2)
        q=92
        while True:
            b=io.BytesIO(); im.save(b,"PNG",compress_level=6)
            if b.tell()<=150000 or q<=40: break
            q-=10
        open(fn,"wb").write(b.getvalue())
        rows.append(dict(rid=int(r.rid),ra=ra,dec=dec,mag=float(r.mag),exp=EXP,det=int(det),stamp=fn,
                         centroid_off_px=off_px,peak_off_px=pkoff,verdict=verdict,detail=f"bytes {b.tell()}"))
        print(int(r.rid),verdict,off_px,pkoff,flush=True)
    del img
pd.DataFrame(rows).to_csv(f"{OUT}/pixel_log.csv",index=False)
print(pd.DataFrame(rows).to_string(index=False)); print("DONE")
