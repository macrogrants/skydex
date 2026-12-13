"""CAS-type asymmetry A for muse_galasym (RULES.md frozen 2026-12-13)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np
PX=0.055; HALF=90; N=181
def _aperture_stats(Iclip, valid, cx, cy, r_px):
    """sum|I-I180| and sum I over aperture about integer centre (cx,cy); pairs where both finite.
    Returns (num, den, coverage) with coverage vs full-plane aperture pixel count."""
    x0=int(np.floor(cx-r_px)); x1=int(np.ceil(cx+r_px)); y0=int(np.floor(cy-r_px)); y1=int(np.ceil(cy+r_px))
    xs=np.arange(x0,x1+1); ys=np.arange(y0,y1+1)
    xx,yy=np.meshgrid(xs,ys)
    mask_plane=((xx-cx)**2+(yy-cy)**2)<=r_px*r_px
    total=int(mask_plane.sum())
    inb=(xx>=0)&(xx<N)&(yy>=0)&(yy<N)
    px=np.where(inb, xx, 0); py=np.where(inb, yy, 0)
    vals=Iclip[py,px]; ok=inb & valid[py,px]
    # partner indices
    qx=2*cx-xx; qy=2*cy-yy
    inbp=(qx>=0)&(qx<N)&(qy>=0)&(qy<N)
    pqx=np.where(inbp,qx,0); pqy=np.where(inbp,qy,0)
    pvals=Iclip[pqy,pqx]; pok=inb & inbp & valid[py,px] & valid[pqy,pqx]
    m=mask_plane & pok
    if m.sum()==0 or total==0:
        return 0.0,0.0,0.0
    num=float(np.abs(vals[m]-pvals[m]).sum()); den=float(vals[m].sum())
    cov=float(m.sum())/float(total)
    return num,den,cov

def measure_A(stamp, r50_arcsec):
    """stamp: 181x181 float (nJy/px), nan allowed. Returns dict."""
    stamp=np.asarray(stamp,dtype=float)
    yy,xx=np.mgrid[0:N,0:N]
    r=np.hypot(xx-HALF,yy-HALF)*PX
    ann=(r>=3.0)&(r<=4.9)&np.isfinite(stamp)
    if ann.sum()<100:
        return dict(A=np.nan,A_raw=np.nan,A_bkg=np.nan,bg=np.nan,bg_sigma=np.nan,r_A=np.nan,dx=0,dy=0,coverage=0.0,den=0.0,nbkg=0)
    bg=float(np.median(stamp[ann]))
    sigma=float(1.4826*np.median(np.abs(stamp[ann]-bg)))
    I=np.where(np.isfinite(stamp),stamp-bg,0.0)
    valid=np.isfinite(stamp)
    Iclip=np.clip(I,0,None)
    r_A=float(min(2.0,max(0.75,3.0*float(r50_arcsec))))
    r_px=r_A/PX
    best=None
    for dy in range(-3,4):
        for dx in range(-3,4):
            cx,cy=HALF+dx,HALF+dy
            num,den,cov=_aperture_stats(Iclip,valid,cx,cy,r_px)
            if den<=0 or cov<0.80:
                araw=np.inf
            else:
                araw=num/den
            key=(araw, dx*dx+dy*dy, dx, dy)
            if best is None or key<best[0]:
                best=(key,num,den,cov,araw,dx,dy)
    _,num,den,cov,araw,dx,dy=best
    if not np.isfinite(araw) or den<=0:
        return dict(A=np.nan,A_raw=np.nan,A_bkg=np.nan,bg=bg,bg_sigma=sigma,r_A=r_A,dx=int(dx),dy=int(dy),coverage=float(cov),den=float(den),nbkg=0)
    # background / masked-noise term from 8 offset apertures
    offs=[(58,0),(-58,0),(0,58),(0,-58),(42,42),(42,-42),(-42,42),(-42,-42)]
    bvals=[]
    for ox,oy in offs:
        cx,cy=HALF+ox,HALF+oy
        bnum,bden,bcov=_aperture_stats(Iclip,valid,cx,cy,r_px)
        if bcov>=0.80:
            bvals.append(bnum/den)
    abkg=float(np.median(bvals)) if bvals else 0.0
    return dict(A=float(araw-abkg),A_raw=float(araw),A_bkg=float(abkg),bg=bg,bg_sigma=sigma,
                r_A=r_A,dx=int(dx),dy=int(dy),coverage=float(cov),den=float(den),nbkg=len(bvals))
