# shared photometry: circles with sub-pixel overlap, ring sky, source mask, random empty places
import sys; sys.path.insert(0,'WORK/blind/scripts')
from lib import *
import numba as nb
@nb.njit(cache=True)
def circ(img,ok,xs,ys,r,sub=11):
    n=len(xs); f=np.zeros(n); a=np.zeros(n); R=int(r)+2; ny,nx=img.shape
    for i in range(n):
        x0=int(np.floor(xs[i]+.5)); y0=int(np.floor(ys[i]+.5)); s=0.; w=0.
        for y in range(y0-R,y0+R+1):
            for x in range(x0-R,x0+R+1):
                if x<0 or y<0 or x>=nx or y>=ny: continue
                d=np.hypot(x-xs[i],y-ys[i])
                if d>r+.8: continue
                if d<r-.8: q=1.
                else:
                    c=0
                    for j in range(sub):
                        for k in range(sub):
                            if (x-.5+(k+.5)/sub-xs[i])**2+(y-.5+(j+.5)/sub-ys[i])**2<=r*r: c+=1
                    q=c/(sub*sub)
                if ok[y,x]: s+=q*img[y,x]; w+=q
        f[i]=s; a[i]=w
    return f,a
@nb.njit(cache=True)
def ring(img,ok,xs,ys,r1,r2):
    n=len(xs); m=np.full(n,np.nan); cnt=np.zeros(n); R=int(r2)+2; ny,nx=img.shape; buf=np.empty((2*R+3)**2)
    for i in range(n):
        x0=int(np.floor(xs[i]+.5)); y0=int(np.floor(ys[i]+.5)); k=0
        for y in range(max(0,y0-R),min(ny,y0+R+1)):
            for x in range(max(0,x0-R),min(nx,x0+R+1)):
                d=np.hypot(x-xs[i],y-ys[i])
                if d>=r1 and d<=r2 and ok[y,x]: buf[k]=img[y,x]; k+=1
        if k<30: continue
        v=buf[:k].copy()
        for _ in range(6):
            md=np.median(v); sd=1.4826*np.median(np.abs(v-md)); u=v[np.abs(v-md)<=3*sd]
            if len(u)==len(v): break
            v=u
        m[i]=v.mean(); cnt[i]=k
    return m,cnt
def cat():
    c=fits.getdata(CAT); return {k:np.array(c[k],float) for k in ['ID','X','Y','MAG_F225W','MAG_F275W','MAG_F336W','FLUX_F225W','FLUX_F275W','FLUX_F336W','FLUXERR_F336W','MAG_F606W','MAG_F775W','AREAF','FWHM','STAR','STELLARITY','UVUDF_COVERAGE','UVUDF_EDGEFLG','Z_BPZ','SPECZ']}
def srcmask(shape,scale,ox=0,oy=0,C=None):   # True where a F336W source is; scale = 1 for 30 mas grid, 2 for 60 mas; ox,oy = crop origin in 30 mas pixels
    C=C or cat(); m=np.zeros(shape,bool); s=C['FLUX_F336W']/C['FLUXERR_F336W']; good=(s>3)&(C['FLUX_F336W']>0)&(C['MAG_F336W']<29)
    for x,y,a,mg in zip(C['X'][good]-1-ox,C['Y'][good]-1-oy,C['AREAF'][good],C['MAG_F336W'][good]):
        r=max(0.35/0.03,1.3*np.sqrt(a/np.pi))+ (25-mg)*3*(mg<25); X=(x-(scale-1)*.5)/scale; Y=(y-(scale-1)*.5)/scale; r/=scale
        y0,y1,x0,x1=[int(v) for v in (max(0,Y-r-1),max(0,Y+r+2),max(0,X-r-1),max(0,X+r+2))]
        if y0>=shape[0] or x0>=shape[1]: continue
        yy,xx=np.ogrid[y0:min(y1,shape[0]),x0:min(x1,shape[1])]; m[y0:y1,x0:x1]|=((xx-X)**2+(yy-Y)**2<=r*r)
    return m
def gal():
    import csv
    r=list(csv.DictReader(open(B+'../blind/positions.csv'))); ra=np.array([float(q['ra_jwst_frame']) for q in r]); de=np.array([float(q['dec_jwst_frame']) for q in r])
    # UVUDF frame = JWST frame + (-0.063, +0.262) arcsec
    x,y=sky2p30(ra-0.063/3600/np.cos(np.radians(de)),de+0.262/3600); return [q['name'] for q in r],x,y
def measure(img,ok,mask,xs,ys,px,rs=(0.3,0.15)):   # xs,ys in this image's pixels (0-based); returns {r: (flux, area fraction)}, sky per pixel
    sk,n=ring(img,ok&~mask,xs,ys,0.6/px,1.5/px); o={}
    for r in rs:
        f,a=circ(img,ok,xs,ys,r/px); A=np.pi*(r/px)**2; o[r]=(f*A/np.maximum(a,1e-9)-sk*A,a/A)
    return o,sk

def detmask(im,sigmap,ok,px,nsig=3.0,grow=0.12):
    """True where the image itself shows a source: smoothed (gaussian sigma 0.075 arcsec), above nsig times its own noise, at least 0.02 arcsec^2 connected, grown a little"""
    from scipy.ndimage import gaussian_filter,label,binary_dilation
    s=0.075/px; q=np.where(ok,im/sigmap,0).astype(np.float32); g=gaussian_filter(q,s,truncate=3); v=g[ok][::17]; md=np.median(v); sd=1.4826*np.median(np.abs(v-md)); d=(g-md>nsig*sd)&ok
    l,n=label(d); c=np.bincount(l.ravel()); keep=c*px*px>=0.02; keep[0]=False; d=keep[l]; R=int(round(grow/px)); yy,xx=np.mgrid[-R:R+1,-R:R+1]; return binary_dilation(d,xx**2+yy**2<=R*R)
