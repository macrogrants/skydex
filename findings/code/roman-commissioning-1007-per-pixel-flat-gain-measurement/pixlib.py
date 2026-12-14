"""muse_1007flatpix shared per-frame library (RULES.md frozen estimator).

Mask/plane/clip are the muse_1007skyflat estimator verbatim: bbox+2
primary mask for every source (no discs in primary; Amendment C1),
bright variant adds mag<19 discs (20/12/8 arcsec table) on top, discs
via cached templates; 128-px block medians valid iff >=1000 px and
>=50% of block; OLS plane over block centres
u=(x*128+64-2043.5)/2043.5; two-pass 5-sigma clip. Adds the per-pixel
fractional residual f=(data*SB-model)/a and the wave-39 flatpix
high-pass/clip helpers (muse_kepflatpix pixlib, adapted).
L2 range reads + L4 catalogue in memory only."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, io
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, requests, pyarrow.parquet as pq
import l3io

SB=1e15/206264.806**2
ARCSEC_PER_PIX=0.1092
BUCKET="https://stpubdata.s3.amazonaws.com/"
_s=requests.Session(); _s.headers["User-Agent"]="python-requests"
_DISCS={}

def radius_arcsec(mag, bright=False):
    if not np.isfinite(mag):
        base=0.8
    elif mag<17:
        base=20.0
    elif mag<18:
        base=12.0
    elif mag<19:
        base=8.0
    elif mag<20:
        base=5.0
    elif mag<21:
        base=3.0
    elif mag<22:
        base=2.0
    elif mag<24:
        base=1.2
    else:
        base=0.8
    if bright and np.isfinite(mag) and mag<19:
        base*=2.0
    return base

def disc_template(rad_px):
    r=int(np.ceil(rad_px)); key=r
    if key not in _DISCS:
        yy,xx=np.mgrid[-r:r+1,-r:r+1]
        _DISCS[key]=(xx**2+yy**2)<=rad_px**2
    return _DISCS[key],r

def catalogue_mask(shape, cat, bright=False):
    """Amendment M1 (mechanics only): bbox union via a difference array
    (exact integer rectangle-union, identical mask to per-rectangle slice
    assignment); bright mag<19 discs unchanged (cached templates)."""
    H,W=shape
    mask=np.zeros(shape,dtype=bool)
    if cat is None or cat.num_rows==0:
        return mask
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows,np.nan)
    x=col("x_psf").astype(float); y=col("y_psf").astype(float)
    pf=col("psf_flux").astype(float)
    with np.errstate(invalid="ignore",divide="ignore"):
        mag=np.where(pf>0,31.4-2.5*np.log10(np.where(pf>0,pf,1.0)),np.inf)
    xmin=col("bbox_xmin").astype(float); xmax=col("bbox_xmax").astype(float)
    ymin=col("bbox_ymin").astype(float); ymax=col("bbox_ymax").astype(float)
    m=np.isfinite(xmin)&np.isfinite(xmax)&np.isfinite(ymin)&np.isfinite(ymax)
    if m.any():
        x0=np.clip(np.trunc(xmin[m]).astype(int)-2,0,W); x1=np.clip(np.trunc(xmax[m]).astype(int)+3,0,W)
        y0=np.clip(np.trunc(ymin[m]).astype(int)-2,0,H); y1=np.clip(np.trunc(ymax[m]).astype(int)+3,0,H)
        ok=(x1>x0)&(y1>y0)
        x0,y0,x1,y1=x0[ok],y0[ok],x1[ok],y1[ok]
        diff=np.zeros((H+1,W+1),dtype=np.int32)
        np.add.at(diff,(y0,x0),1); np.add.at(diff,(y1,x0),-1)
        np.add.at(diff,(y0,x1),-1); np.add.at(diff,(y1,x1),1)
        mask |= diff.cumsum(axis=0).cumsum(axis=1)[:H,:W]>0
    if not bright:
        return mask
    for i in range(len(x)):
        if not (np.isfinite(x[i]) and np.isfinite(y[i]) and np.isfinite(mag[i]) and mag[i]<19):
            continue
        rad=radius_arcsec(float(mag[i]),bright=False)/ARCSEC_PER_PIX
        tmpl,r=disc_template(rad)
        cx,cy=int(round(x[i])),int(round(y[i]))
        y0,y1=cy-r,cy+r+1; x0,x1=cx-r,cx+r+1
        sy0,sx0=0,0; sy1,sx1=tmpl.shape
        if y0<0:
            sy0=-y0; y0=0
        if x0<0:
            sx0=-x0; x0=0
        if y1>H:
            sy1-=(y1-H); y1=H
        if x1>W:
            sx1-=(x1-W); x1=W
        if y1>y0 and x1>x0:
            mask[y0:y1,x0:x1]|=tmpl[sy0:sy1,sx0:sx1]
    return mask

def clipped(data, usable0, passes=2, sigma=5.0):
    usable=usable0.copy()
    for _ in range(passes):
        if int(usable.sum())==0:
            break
        vals=data[usable]
        med=float(np.median(vals)); mad=float(np.median(np.abs(vals-med)))
        sig=1.4826*mad
        if sig<=0 or not np.isfinite(sig):
            break
        new=usable&(data>=med-sigma*sig)&(data<=med+sigma*sig)
        if int(new.sum())==int(usable.sum()):
            usable=new; break
        usable=new
    return usable

EDGES128=list(range(0,4088,128))+[4088]

def block_grid(data, usable, block=128, min_px=1000, min_frac=0.5):
    H,W=data.shape
    ey=list(range(0,H,block))+[H]; ex=list(range(0,W,block))+[W]
    G=np.full((len(ey)-1,len(ex)-1),np.nan); C=np.zeros_like(G,dtype=int)
    for iy in range(len(ey)-1):
        for ix in range(len(ex)-1):
            ys,ye,xs,xe=ey[iy],ey[iy+1],ex[ix],ex[ix+1]
            u=usable[ys:ye,xs:xe]; cnt=int(u.sum()); C[iy,ix]=cnt
            if cnt>=min_px and cnt>=min_frac*u.size:
                G[iy,ix]=float(np.median(data[ys:ye,xs:xe][u]))
    return G,C,ey,ex

def plane_from_grid(G, ey=None, ex=None):
    ys,xs=np.where(np.isfinite(G)); vals=G[ys,xs]
    if len(vals)<50:
        return (np.nan,np.nan,np.nan,0)
    if ey is None:
        u=(xs*128.0+64.0-2043.5)/2043.5; v=(ys*128.0+64.0-2043.5)/2043.5
    else:
        H=ey[-1]; W=ex[-1]
        xc=0.5*(np.asarray(ex[:-1])+np.asarray(ex[1:])-1)
        yc=0.5*(np.asarray(ey[:-1])+np.asarray(ey[1:])-1)
        u=(xc[xs]-(W-1)/2.0)/((W-1)/2.0); v=(yc[ys]-(H-1)/2.0)/((H-1)/2.0)
    A=np.column_stack([np.ones_like(u),u,v])
    coef,*_=np.linalg.lstsq(A,vals,rcond=None)
    return float(coef[0]),float(coef[1]),float(coef[2]),len(vals)

def fractional(data, plane):
    a,bx,by=plane[0],plane[1],plane[2]
    H,W=data.shape
    u=(np.arange(W,dtype=np.float64)-(W-1)/2.0)/((W-1)/2.0)
    v=(np.arange(H,dtype=np.float64)-(H-1)/2.0)/((H-1)/2.0)
    model=a+bx*u[None,:]+by*v[:,None]
    f=(data.astype(np.float64)*SB-model)/a
    return f.astype(np.float32)

def fetch_frame(exp, det, prog=1007, filt="F062"):
    fl=filt.lower()
    key=f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr=l3io.header(key); meta=l3io.meta_bits(hdr[0])
    data=l3io.read_array(key,"data",hdr=hdr).astype(np.float32)
    dq=l3io.read_array(key,"dq",hdr=hdr)
    try:
        dq2=l3io.read_array(key,"dq2",hdr=hdr)
    except Exception:
        dq2=np.zeros_like(dq)
    ckey=f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    resp=_s.get(BUCKET+ckey,timeout=300); resp.raise_for_status()
    cat=pq.read_table(io.BytesIO(resp.content))
    return data,dq,dq2,cat,meta

def measure_frame_full(exp, det, prog=1007, filt="F062"):
    data,dq,dq2,cat,meta=fetch_frame(exp,det,prog,filt)
    base=np.isfinite(data)&(dq==0)&(dq2==0)
    cmask=catalogue_mask(data.shape,cat,bright=False)
    usable0=base&(~cmask); frac0=float(usable0.sum())/data.size
    usable=clipped(data,usable0,passes=2,sigma=5.0)
    Gcal,C,ey,ex=block_grid(data.astype(np.float64),usable,block=128)
    G=Gcal*SB; plane=plane_from_grid(G)
    f=fractional(data,plane)
    cmask_b=catalogue_mask(data.shape,cat,bright=True)
    usable_b=clipped(data,base&(~cmask_b),passes=2,sigma=5.0)
    conv=float(meta.get("conversion_megajanskys",np.nan))
    ncat=int(cat.num_rows); shape=data.shape
    del data,dq,dq2,cat,cmask,cmask_b
    return dict(f=f,usable=usable,usable_b=usable_b,G=G,C=C,plane=plane,
                frac0=frac0,nblocks=int(plane[3]),conv=conv,shape=shape,ncat=ncat)

def highpass(mean_map, valid, block=128, min_valid=8000):
    Hh,Ww=mean_map.shape
    ey=list(range(0,Hh,block))+[Hh]; ex=list(range(0,Ww,block))+[Ww]
    H=np.full(mean_map.shape,np.nan,dtype=np.float32)
    vhp=np.zeros(mean_map.shape,dtype=bool)
    for iy in range(len(ey)-1):
        for ix in range(len(ex)-1):
            ys,ye,xs,xe=ey[iy],ey[iy+1],ex[ix],ex[ix+1]
            v=valid[ys:ye,xs:xe]
            if int(v.sum())>=min_valid:
                vals=mean_map[ys:ye,xs:xe][v]; med=float(np.median(vals))
                H[ys:ye,xs:xe]=(mean_map[ys:ye,xs:xe]-med).astype(np.float32)
                vhp[ys:ye,xs:xe]=v
    return H,vhp

def pearson(a,b):
    a=np.asarray(a,dtype=np.float64).ravel(); b=np.asarray(b,dtype=np.float64).ravel()
    m=np.isfinite(a)&np.isfinite(b)
    if int(m.sum())<10:
        return np.nan
    x=a[m]-a[m].mean(); y=b[m]-b[m].mean()
    d=np.sqrt((x*x).sum()*(y*y).sum())
    return float((x*y).sum()/d) if d>0 else np.nan

def clip_bounds(H, valid, nsig=5.0):
    vals=H[valid&np.isfinite(H)].astype(np.float64)
    med=float(np.median(vals)); mad=float(np.median(np.abs(vals-med)))
    s=1.4826*mad
    return med-nsig*s, med+nsig*s, med, s

def apply_clip(H, lo, hi):
    return np.clip(H,lo,hi)

def is_badq(res):
    return res["frac0"]<0.20 or res["nblocks"]<100 or not np.isfinite(res["conv"]) or not np.isfinite(res["plane"][0])
