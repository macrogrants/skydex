import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import re, warnings
warnings.simplefilter("ignore")
import numpy as np, sys
sys.path.insert(0,"code/muse_cirrus")
import l3io
from scipy import ndimage
PS=0.055; SPX=0.55; SB_FACTOR=1e15/(206265.0**2)
SIGMAS=(3.0,6.0,12.0,24.0)
BLOCKS={
 "1062": dict(visit="v01001001005001",filt="f158",cells=[f"057m50x{x}y{y}" for x in range(38,42) for y in range(49,53)],second_filt="f062",second_visit="v01001001001001",field="EDFS"),
 "1084": dict(visit="v02002001001001",filt="f158",cells=[f"261p72x{x}y{y}" for x in range(34,38) for y in range(64,68)],second_filt="f184",second_visit="v05001001002001",field="PFAC"),
}
def key_for(prog,visit,cell,filt): return f"roman/public/{prog}/L3/r0{prog}_p_{visit}_{cell}_{filt}_coadd.asdf"
def mask_radius(m):
    if m<17: return 20.0
    if m<18: return 12.0
    if m<19: return 8.0
    if m<20: return 5.0
    if m<21: return 3.0
    if m<22: return 2.0
    if m<24: return 1.2
    return 0.8
def parse_wcsinfo(y):
    i=y.find("\n    wcsinfo:")
    if i<0: i=y.find("wcsinfo:")
    seg=y[i:i+4000]
    def f(n): return float(re.search(rf"\b{n}: ([-+0-9.eE]+)",seg).group(1))
    m=re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]",seg)
    pc=np.array([[float(v) for v in m.group(1).split(",")],[float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"),f("dec_ref"),f("x_ref"),f("y_ref"),f("pixel_scale_ref"),float(pc[0,0]),float(pc[0,1]),float(pc[1,0]),float(pc[1,1]))
def pix2world(x,yv,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W; pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    u=pc@np.vstack([np.atleast_1d(np.asarray(x,float).ravel())-xr,np.atleast_1d(np.asarray(yv,float).ravel())-yr])
    xi,eta=cd*u[0],cd*u[1]; rho=np.hypot(xi,eta); cc=np.arctan(rho)
    dec=np.arcsin(np.cos(cc)*np.sin(d0)+np.where(rho>0,eta*np.sin(cc)*np.cos(d0)/np.maximum(rho,1e-30),0))
    ra=np.radians(ra0)+np.arctan2(xi*np.sin(cc),rho*np.cos(d0)*np.cos(cc)-eta*np.sin(d0)*np.sin(cc))
    return (np.degrees(ra)%360).reshape(np.shape(x)),np.degrees(dec).reshape(np.shape(x))
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,a,b,c,d=W; pc=np.array([[a,b],[c,d]]); d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(np.atleast_1d(np.asarray(ra,float))); dd=np.radians(np.atleast_1d(np.asarray(dec,float)))
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(dd)*np.sin(d0)+np.cos(dd)*np.cos(d0)*np.cos(dra)
    xi=np.cos(dd)*np.sin(dra)/den; eta=(np.sin(dd)*np.cos(d0)-np.cos(dd)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.vstack([xi/cd,eta/cd]); return u[0]+xr,u[1]+yr
def fetch_native(key):
    y,offs,fb,size=l3io.header(key); W=parse_wcsinfo(y)
    img=l3io.read_array(key,"data",hdr=(y,offs,fb,size)).astype(np.float32)
    return img,W,l3io.meta_bits(y)
def catalogue_mask(shape,W,merged,ra_c,dec_c):
    H,Wd=shape; dra=(merged.ra.values-ra_c+180)%360-180
    sel=(np.abs(dra*np.cos(np.radians(dec_c)))<0.07)&(np.abs(merged.dec.values-dec_c)<0.07)&(merged.fl158.values>0)
    src=merged[sel]; xs,ys=world2pix(src.ra.values,src.dec.values,W); mask=np.zeros(shape,dtype=bool)
    radii=np.array([mask_radius(float(m)) for m in src.m158.values])/PS
    for x0,y0,rad in zip(xs,ys,radii):
        if not np.isfinite(x0): continue
        xi,yi=int(round(x0)),int(round(y0)); xlo,xhi=max(0,int(xi-rad-1)),min(Wd,int(xi+rad+2)); ylo,yhi=max(0,int(yi-rad-1)),min(H,int(yi+rad+2))
        if xlo>=xhi or ylo>=yhi: continue
        yy,xx=np.mgrid[ylo:yhi,xlo:xhi]; mask[ylo:yhi,xlo:xhi]|=(xx-x0)**2+(yy-y0)**2<=rad**2
    errs=[]; idx=np.where((xs>5)&(xs<Wd-5)&(ys>5)&(ys<H-5))[0][:200]
    if len(idx):
        r2,d2=pix2world(xs[idx],ys[idx],W); errs=np.hypot((r2-src.ra.values[idx])*np.cos(np.radians(dec_c)),d2-src.dec.values[idx])*3600.0
    return mask,float(np.max(errs)) if len(errs) else np.nan,len(src)
def bin_native(img,mask):
    fin=np.isfinite(img); unm=fin&(~mask)
    ssum=np.where(unm,img,0.0).reshape(500,10,500,10).sum(axis=(1,3)); ucnt=unm.reshape(500,10,500,10).sum(axis=(1,3)).astype(np.float32); fcnt=fin.reshape(500,10,500,10).sum(axis=(1,3)).astype(np.float32)
    with np.errstate(invalid="ignore",divide="ignore"): mean=np.where(ucnt>0,ssum/np.maximum(ucnt,1),np.nan)
    return ((mean*SB_FACTOR).astype(np.float32),(ucnt/100.0).astype(np.float32),(fcnt/100.0).astype(np.float32))
def background_large(sb,w):
    # RULES B1: 32-superpixel blocks, 9x9 median (~158 arcsec), bilinear upsample
    usable=np.isfinite(sb)&(w>=0.3); sbn=np.where(usable,sb,np.nan); gmed=np.nanmedian(sbn) if usable.any() else 0.0
    # 500 = 15*32 + 20 ; pad to 512 with nan then block 32 -> 16x16
    pad=np.full((512,512),np.nan,np.float32); pad[:500,:500]=sbn
    core=pad.reshape(16,32,16,32)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); blk=np.nanmedian(core,axis=(1,3))
    blk=np.where(np.isfinite(blk),blk,gmed); blk=ndimage.median_filter(blk,size=9,mode="nearest")
    yy=(np.arange(500)-15.5)/32.0; Y,X=np.meshgrid(yy,yy,indexing="ij")
    bg=ndimage.map_coordinates(blk,[Y,X],order=1,mode="nearest")
    resid=np.where(usable,sb-bg,0.0).astype(np.float32); resid_nan=np.where(usable,sb-bg,np.nan).astype(np.float32)
    return bg.astype(np.float32),resid,resid_nan
def detect(resid,w,sigmas=SIGMAS):
    kernels={}; peaks=[]; edge=np.zeros_like(w,bool); e=int(30/SPX); edge[:e,:]=edge[-e:,:]=True; edge[:,:e]=edge[:,-e:]=True
    for sig in sigmas:
        sp=sig/SPX; den=ndimage.gaussian_filter(w,sp,mode="constant"); num=ndimage.gaussian_filter(resid*w,sp,mode="constant")
        sm=np.where(den>0.05,num/np.maximum(den,1e-12),0.0); sel=(w>=0.5)&(~edge); vals=sm[sel]; med=np.median(vals); mad=np.median(np.abs(vals-med)); sig_sn=1.4826*mad if mad>0 else np.nan
        sn=sm/sig_sn if sig_sn and np.isfinite(sig_sn) else np.zeros_like(sm)
        fp=int(np.ceil(2*sp)); fp+=(fp%2==0); mx=ndimage.maximum_filter(sn,size=fp,mode="nearest")
        ys,xs=np.where((sn>=mx)&(sn>=4.0))
        for yv,xv in zip(ys,xs): peaks.append(dict(sigma=float(sig),x=float(xv),y=float(yv),sn=float(sn[yv,xv])))
        kernels[float(sig)]=dict(sn=sn.astype(np.float32),sm=sm.astype(np.float32),sigma_sn=float(sig_sn),den=den.astype(np.float32))
    return kernels,peaks
def dedup(peaks,thresh,radius_as=15.0):
    cand=sorted([p for p in peaks if p["sn"]>=thresh],key=lambda p:-p["sn"]); kept=[]; r2=(radius_as/SPX)**2
    for p in cand:
        if all((p["x"]-q["x"])**2+(p["y"]-q["y"])**2>r2 for q in kept): kept.append(p)
    return kept
def morphology(snmap,resid_nan,x,y):
    lab,n=ndimage.label(snmap>=3.0); li=lab[int(round(y)),int(round(x))]
    if li==0: return dict(major_as=0.0,minor_as=0.0,ratio=0.0,equiv_r_as=0.0,region_n=0,pa_deg=np.nan,cross_peak=np.nan,cross_flank_ratio=np.nan,sigma_w_as=np.nan)
    ys,xs=np.where(lab==li); pts=np.c_[xs*SPX,ys*SPX].astype(float); cen=pts.mean(axis=0); q=pts-cen
    cov=np.cov(q.T) if len(pts)>3 else np.eye(2)
    vals,vecs=np.linalg.eigh(cov); order=np.argsort(vals)[::-1]; vals=vals[order]; vecs=vecs[:,order]
    proj=q@vecs; major=float(proj[:,0].max()-proj[:,0].min()); minor=float(proj[:,1].max()-proj[:,1].min())
    pa=float(np.degrees(np.arctan2(vecs[1,0],vecs[0,0])))
    sig_w=float(np.sqrt(max(vals[1],0))) if len(vals)>1 else np.nan
    # cross profile: resid_nan sampled per perpendicular bin, points in central 50% along major
    yy,xx=np.mgrid[0:resid_nan.shape[0],0:resid_nan.shape[1]]
    dx=(xx*SPX)- (x*SPX); dy=(yy*SPX)-(y*SPX)
    # major axis unit (vecs col0 in x,y-superpixel coords -> arcsec same scale)
    u=vecs[:,0]; v=vecs[:,1]; along=dx*u[0]+dy*u[1]; perp=dx*v[0]+dy*v[1]
    L2=max(major/4.0,1.0); central=np.abs(along)<=L2
    vals_r=np.where(np.isfinite(resid_nan),resid_nan,np.nan)
    def prof(lo,hi):
        m=central&(perp>=lo)&(perp<hi)&np.isfinite(vals_r); return float(np.nanmean(vals_r[m])) if m.sum()>5 else np.nan
    peak=prof(-3,3); flank=np.nan
    if sig_w and np.isfinite(sig_w) and sig_w>0:
        f1=prof(2*sig_w-1.5,2*sig_w+1.5); f2=prof(-2*sig_w-1.5,-2*sig_w+1.5)
        cand=[v for v in (f1,f2) if np.isfinite(v)]; flank=float(np.max(cand)/peak) if cand and peak and peak>0 else np.nan
    return dict(major_as=major,minor_as=minor,ratio=float(major/minor) if minor>0 else 0.0,equiv_r_as=float(np.sqrt(len(pts)*SPX**2/np.pi)),region_n=int(len(pts)),pa_deg=pa,cross_peak=float(peak) if peak==peak else np.nan,cross_flank_ratio=flank,sigma_w_as=sig_w)
