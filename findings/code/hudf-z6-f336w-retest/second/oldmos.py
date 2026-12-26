"""Old UVUDF mosaics, my own aperture sums at the ten galaxies and at blank places; also the first reduction's new mosaic with my own code.  usage: oldmos.py f336w|f275w|f225w|new"""
import numpy as np, sys, json, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree
S='WORK/second'; U='PILOT/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_%s_v2.0_%s.fits'
flt=sys.argv[1]; Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); off=Z['off']; cd=np.cos(np.radians(-27.7833)); rng=np.random.default_rng(5)
if flt=='new':
    z=np.load(S+'/../out/native_main.npz'); I=z['m']; W=z['w']; W=W/np.nanpercentile(W[1500:3200:4,1500:3200:4],98); px=.04; N=4700; pos=np.c_[N/2-.5-Z['xy'][:,0]/px,N/2-.5+Z['xy'][:,1]/px]; ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; bad=~np.isfinite(I)|(W<.5); I=np.nan_to_num(I)
else:
    h=fits.open(U%(flt,'drz'),memmap=True)[0]; hd=h.header; ZP=-2.5*np.log10(hd['PHOTFLAM'])-21.1-5*np.log10(hd['PHOTPLAM'])+18.692; w=WCS(hd,naxis=2); w.sip=None; I=np.array(h.data,'f4'); px=.06; r=np.array(fits.open(U%(flt,'rms'),memmap=True)[0].data,'f4'); bad=~np.isfinite(I)|(I==0)|~np.isfinite(r)|(r<=0)|(r>3*np.median(r[(r>0)&np.isfinite(r)][::50])); del r; I=np.nan_to_num(I)
    pos=np.array(w.all_world2pix(Z['ra']-off[0]/3600/cd,Z['dec']-off[1]/3600,0)).T
MAG={'f336w':28.52,'f275w':28.32,'f225w':27.16,'new':28.52}[flt]; EE={.15:.775 if flt in('f336w','new') else .75,.2:.82 if flt in('f336w','new') else .80,.3:.86 if flt in('f336w','new') else .85}; TEN=['G%d'%k for k in range(1,11)]; print(flt,'AB zero point',round(ZP,3))
sub=(np.arange(5)-2)/5
def ap(p,r):
    out=np.full(len(p),np.nan); h=int(r/px)+2
    for i,(x,y) in enumerate(p):
        if not(60<x<I.shape[1]-60 and 60<y<I.shape[0]-60): continue
        X,Y=int(round(x)),int(round(y)); yy,xx=np.mgrid[-h:h+1,-h:h+1]; f=np.zeros(yy.shape)
        for a in sub:
            for b in sub: f+=np.hypot(xx+X+a-x,yy+Y+b-y)<r/px
        f/=25; cut=I[Y-h:Y+h+1,X-h:X+h+1]; b=bad[Y-h:Y+h+1,X-h:X+h+1]
        if (f*b).sum()>.05*f.sum(): continue
        out[i]=(f*cut).sum()
    return out
a,b=NM['grid']; c0,c1=NM['blank']; B=pos[c0:c1]; gal=pos[a:b].reshape(10,25,2)
res={}
for r in (.15,.2,.3):
    v=ap(B,r); ok=np.isfinite(v); BB=B[ok]; v=v[ok]; T=cKDTree(BB); loc=np.median(v[T.query(BB,k=41)[1][:,1:]],1); d=v-loc
    # blank places that hold an obvious source of the image itself are kept in the first line and dropped (5 sigma, r=0.2) in the second
    med=np.median(d); s=1.4826*np.median(abs(d-med)); g=np.array([[ap(gal[k,j][None],r)[0]-np.median(v[T.query(gal[k,j],k=40)[1]])-med for j in range(25)] for k in range(10)]); c=g[:,12]; q=10**(-.4*(MAG-ZP))*EE[r]; use=np.isfinite(c); res[r]=(c,s,d.std(),q)
    for lab,D in (('all blank places',d),('without 5-sigma ones',d[abs(d-med)<5*s])):
        n=use.sum(); bs=rng.choice(D,(40000,n)).mean(1)-med; print(f' r={r} {lab} ({len(D)}): stack of {n} = {c[use].mean():+.5f} +- {bs.std():.5f} ({c[use].mean()/bs.std():+.2f} sigma); claim {q:.5f} = {q/bs.std():.1f} sigma, excluded at {(q-c[use].mean())/bs.std():.1f}; blank above claim {np.mean(bs>q):.3%}')
    print('   each / claim:',' '.join(f'{t} {x/q:+.2f}' for t,x in zip(TEN,c)),f'| one-place error / claim {s/q:.2f} core {d.std()/q:.2f} full'); m=np.nanmean(g[use],0); print('   common offsets up to 0.2 arcsec in each axis: max of the stack',round(np.nanmax(m)/q,2),'of the claim')
np.savez(f'{S}/old_{flt}.npz',**{f'c{int(100*r)}':res[r][0]/res[r][3] for r in res},**{f's{int(100*r)}':np.array(res[r][1:3])/res[r][3] for r in res}); print('OLD-DONE')
