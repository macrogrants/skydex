import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np
# pixel-centre aperture photometry on a stamp, centre (cx,cy) in stamp coords
_YY,_XX=np.mgrid[0:45,0:45]
def apflux(stamp,cx,cy,excl=None):
    """stamp 45x45 centred near (22,22) of measurement centre. excl: list of (ex,ey,nrad) in stamp coords
    pixels within 3px of a catalogue source excluded from sky annulus.
    Returns dict flux02,flux04,err02,err04,peak,sky for centre (cx,cy) float in stamp coords."""
    r=np.hypot(_XX-cx,_YY-cy)
    ann=(r>=10)&(r<=16)&np.isfinite(stamp)
    if excl:
        for ex,ey,nr in excl:
            ann &= (np.hypot(_XX-ex,_YY-ey)>nr)
    v=stamp[ann]
    if len(v)<50: return dict(flux02=np.nan,flux04=np.nan,err02=np.nan,err04=np.nan,peak=np.nan,sky=np.nan)
    for _ in range(3):
        m=np.median(v); s=1.4826*np.median(np.abs(v-m))
        if s<=0: break
        v2=v[np.abs(v-m)<3*s]
        if len(v2)<50: break
        v=v2
    sky=float(np.mean(v)); mad=float(1.4826*np.median(np.abs(v-np.median(v))))
    b=np.isfinite(stamp)
    m2=b&(r<=1.818); m4=b&(r<=3.636)
    f02=float(np.nansum(stamp[m2]-sky)); f04=float(np.nansum(stamp[m4]-sky))
    nann=len(v)
    e02=float(mad*np.sqrt(m2.sum()*(1+m2.sum()/max(nann,1)))); e04=float(mad*np.sqrt(m4.sum()*(1+m4.sum()/max(nann,1))))
    pk=float(np.nanmax(stamp[b&(r<=1.5)]-sky)) if (b&(r<=1.5)).any() else np.nan
    return dict(flux02=f02,flux04=f04,err02=e02,err04=e04,peak=pk,sky=sky)
def stamp_at(img,cx,cy,half=22):
    xi,yi=int(round(cx)),int(round(cy))
    st=np.full((2*half+1,2*half+1),np.nan)
    ya,yb=max(yi-half,0),min(yi+half+1,img.shape[0]); xa,xb=max(xi-half,0),min(xi+half+1,img.shape[1])
    st[ya-(yi-half):ya-(yi-half)+(yb-ya), xa-(xi-half):xa-(xi-half)+(xb-xa)]=img[ya:yb,xa:xb]
    return st,(cx-(xi-half)),(cy-(yi-half))
