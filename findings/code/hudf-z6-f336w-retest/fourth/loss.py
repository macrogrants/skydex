"""Detector-loss test with objects chosen by F435W alone (a first try also asked for a 2012 F336W magnitude, which favours objects whose 2012 light is too high by chance). usage: loss.py ring_inner ring_outer
2026 light from the first reduction's mosaic, 2012 light from UVUDF, same circles, same ring sky."""
import numpy as np, json, warnings, logging; warnings.filterwarnings('ignore'); logging.disable(50)
from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates
P='PILOT/dl/'; o=json.load(open('off.json'))['off']; cd=np.cos(np.radians(-27.7833)); ra0,de0=53.1606,-27.7833
c=fits.open(P+'uvudf/cat.fits',memmap=True)[1].data; ur,ud=np.array(c['RA'],float),np.array(c['DEC'],float); mb=np.array(c['MAG_F435W'],float); m3=np.array(c['MAG_F336W'],float); uid=np.array(c['ID'])
z=np.load('WORK/out/native_main.npz'); I=z['m']; W=z['w']; W=W/np.nanpercentile(W[1500:3200:4,1500:3200:4],98); N=4700
hd=fits.open(P+'uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_f336w_v2.0_drz.fits',memmap=True)[0]; w=WCS(hd.header,naxis=2); w.sip=None; zo=-2.5*np.log10(hd.header['PHOTFLAM'])-21.1-5*np.log10(hd.header['PHOTPLAM'])+18.692; zn=-2.5*np.log10(1.292511e-18)-21.1-5*np.log10(3354.6558)+18.692
H=30; yy,xx=np.mgrid[-H:H+1,-H:H+1]*.04; R=np.hypot(xx,yy); import sys; r0,r1=float(sys.argv[1]),float(sys.argv[2]); ring=(R>r0)&(R<r1)
def wt(r,ss=7):
    a=(np.arange(ss)-(ss-1)/2)/ss*.04; return np.mean([np.hypot(xx+i,yy+j)<r for i in a for j in a],0)
WT={r:wt(r) for r in (.15,.2,.3,.45)}
def phot(v,scale):
    if not np.isfinite(v).all(): return [np.nan]*4
    a=np.median(v[ring]); s=1.4826*np.median(abs(v[ring]-a)); u=v[ring]; k=u[abs(u-a)<3*s].mean(); return [np.sum(q*(v-k))*scale for q in WT.values()]
def new(ra,de):
    E=(ra-ra0)*cd*3600-o[0]; n=(de-de0)*3600-o[1]; x,y=N/2-.5-E/.04,N/2-.5+n/.04; X,Y=int(x),int(y)
    if min(X,Y)<35 or max(X,Y)>N-36 or not W[Y,X]>.5 or np.nanmin(np.nan_to_num(W[Y-30:Y+31,X-30:X+31]))<.3: return [np.nan]*4
    return phot(map_coordinates(I[Y-33:Y+34,X-33:X+34],[33+y-Y+yy/.04,33+x-X+xx/.04],order=1),1.)
def old(ra,de):
    x,y=map(float,w.all_world2pix(ra,de,0)); X,Y=int(x),int(y); J=np.array(hd.data[Y-24:Y+25,X-24:X+25],float)
    if J.shape!=(49,49) or (J==0).mean()>.002: return [np.nan]*4
    return phot(map_coordinates(J,[24+y-Y+yy/.06,24+x-X+xx/.06],order=1),(.04/.06)**2*10**(.4*(zn-zo)))
T=cKDTree(np.c_[ur*cd,ud]*3600); s=(mb>25)&(mb<29.5); d=T.query(np.c_[ur*cd,ud]*3600,k=2)[0][:,1]; i=np.where(s&(d>1.)&(abs(ur-53.155)*cd*3600<95)&(abs(ud+27.783)*3600<95))[0]
A=np.array([new(ur[k],ud[k]) for k in i]); B=np.array([old(ur[k],ud[k]) for k in i]); Z=np.load('places.npz'); b=np.where(Z['kind']==1)[0]; bn=np.array([new(Z['ra'][k],Z['de'][k]) for k in b[:900]]); bo=np.array([old(Z['ra'][k],Z['de'][k]) for k in b[:900]]); A-=np.nanmedian(bn,0); B-=np.nanmedian(bo,0); rng=np.random.default_rng(3)
for z_,r in enumerate(WT):
    for lo,hi in ((25,26.5),(26.5,28),(28,29.4)):
        a,e=A[:,z_],B[:,z_]; ok=np.isfinite(a)&np.isfinite(e)&(mb[i]>=lo)&(mb[i]<hi); x=a-e; sd=1.4826*np.nanmedian(abs(x[ok]-np.nanmedian(x[ok]))); ok&=abs(x-np.nanmedian(x[ok]))<6*sd; j=np.where(ok)[0]; bs=[(lambda t:a[t].sum()/e[t].sum())(rng.choice(j,len(j))) for _ in range(3000)]; print(f'ring {r0}-{r1} r={r} F435W {lo}-{hi}: {len(j)} objects, mean F336W {zn-2.5*np.log10(e[j].mean()/.88):.2f}, 2026/2012 {a[j].sum()/e[j].sum():.3f} +- {np.std(bs):.3f}')
