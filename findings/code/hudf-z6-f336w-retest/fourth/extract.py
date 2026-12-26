"""My own check, part B: a fourth, separate look at the 64 raw 2026 exposures. usage: extract.py i/n
For every exposure: header geometry with distortion -> own shift+rotation against the positions of compact F336W-bright objects of the 2012 catalogue -> nearest-pixel samples on a small 40 mas grid (2.4 arcsec wide) around every place."""
import numpy as np, sys, os, glob, json, warnings, logging; warnings.filterwarnings('ignore'); logging.disable(50)
from astropy.io import fits; from astropy.wcs import WCS
i0,n0=map(int,sys.argv[1].split('/')); Z=np.load('places.npz'); RA,DE,KIND=Z['ra'],Z['de'],Z['kind']; ar,ad=Z['ar'],Z['ad']; cd=np.cos(np.radians(-27.7833)); os.makedirs('ex',exist_ok=True)
b=open('WORK/dl/aux/STDPSF_WFC3UV_F336W.fits','rb').read(); psf=np.frombuffer(b[2880:2880+4*56*101*101],'>f4').reshape(56,101,101).astype(float).mean(0); g4=np.arange(-50,51)/4; rr=np.hypot(*np.meshgrid(g4,g4)); psf=np.where(rr<=10,psf,0); psf*=.888/(psf.sum()/16)   # 88.8% of the light inside 0.396 arcsec (STScI)
zp=-2.5*np.log10(1.292511e-18)-21.1-5*np.log10(3354.6558)+18.692; FL=10**(-.4*(28.52-zp)); H=30; gy,gx=np.mgrid[-H:H+1,-H:H+1]*.04
from scipy.ndimage import map_coordinates
fs=sorted(glob.glob('WORK/dl/flc/*_flc.fits'))
for k,f in enumerate(fs):
    e=os.path.basename(f)[:9]
    if k%n0!=i0 or os.path.exists(f'ex/{e}.npy'): continue
    h=fits.open(f,memmap=True); T=h[0].header['EXPTIME']; out=np.full((len(RA),2*H+1,2*H+1),np.nan,'f4'); D={}; pr=[]
    for c in (1,4):
        d=h[c].data.astype('f4'); q=h[c+2].data; d[(q&(1|4|8|16|32|128|256|1024))>0]=np.nan; w=WCS(h[c].header,h)
        x,y=w.all_world2pix(ar,ad,0,quiet=True,tolerance=1e-3,maxiter=30); u=.5/3600; x1,y1=w.all_world2pix(ar+u/cd,ad,0,quiet=True,tolerance=1e-3); x2,y2=w.all_world2pix(ar,ad+u,0,quiet=True,tolerance=1e-3); D[c]=(d,w)
        for n in range(len(ar)):
            if not(40<x[n]<4055 and 40<y[n]<2010): continue
            J=np.array([[x1[n]-x[n],x2[n]-x[n]],[y1[n]-y[n],y2[n]-y[n]]])/.5; X,Y=int(round(x[n])),int(round(y[n])); R=20; v=d[Y-R:Y+R+1,X-R:X+R+1]; m=np.nanmedian(v); s=1.48*np.nanmedian(abs(v-m)); yy,xx=np.mgrid[-R:R+1,-R:R+1]
            E=np.linalg.inv(J)@np.array([(xx+X-x[n]).ravel(),(yy+Y-y[n]).ravel()]); pr.append((n,E[0],E[1],np.clip(np.nan_to_num(v-m,nan=0)/s,-3,8).ravel()))
    # cross-correlate all alignment objects at once: map of summed light against offset (E,N), then per object centroid
    G=np.arange(-20,21)*.04; C=np.zeros((41,41))
    for n,E,N,v in pr: C+=np.exp(-.5*((E[:,None]-G)/.07)**2).T@(v[:,None]*np.exp(-.5*((N[:,None]-G)/.07)**2))
    C-=np.median(C); p=np.unravel_index(C.argmax(),C.shape); s0=np.array([G[p[0]],G[p[1]]]); snr=C.max()/(1.48*np.median(abs(C))); rows=[]
    for n,E,N,v in pr:
        c=s0.copy()
        for _ in range(8):
            W=np.exp(-.5*((E-c[0])**2+(N-c[1])**2)/.09**2)*np.clip(v,-3,8); t=W.sum()
            if t<=3: break
            c=np.clip(c+1.4*(np.array([(W*E).sum(),(W*N).sum()])/t-c),s0-.2,s0+.2)
        else: rows.append(((ar[n]-53.16)*cd*3600,(ad[n]+27.785)*3600,c[0],c[1]))
    r=np.array(rows); K=np.ones(len(r),bool)
    for _ in range(8):   # shift + rotation
        A=np.r_[np.c_[np.ones(K.sum()),np.zeros(K.sum()),-r[K,1]],np.c_[np.zeros(K.sum()),np.ones(K.sum()),r[K,0]]]; q=np.linalg.lstsq(A,np.r_[r[K,2],r[K,3]],rcond=None)[0]; res=np.c_[r[:,2]-q[0]+q[2]*r[:,1],r[:,3]-q[1]-q[2]*r[:,0]]; s=1.48*np.median(abs(res[K])); K=np.hypot(*res.T)<3*max(s,.01)
    info=dict(e=e,T=T,shift=[float(q[0]),float(q[1])],rot=float(q[2]),n=int(K.sum()),scatter=float(s),snr=float(snr),flag=h[0].header.get('EXPFLAG') or h[1].header.get('EXPFLAG'))
    dE=q[0]-q[2]*(DE+27.785)*3600; dN=q[1]+q[2]*(RA-53.16)*cd*3600; ra=RA+dE/3600/cd; de=DE+dN/3600; rng=np.random.default_rng(k)
    for c in (1,4):
        d,w=D[c]; x,y=w.all_world2pix(ra,de,0,quiet=True,tolerance=1e-3,maxiter=30); u=.5/3600; x1,y1=w.all_world2pix(ra+u/cd,de,0,quiet=True,tolerance=1e-3); x2,y2=w.all_world2pix(ra,de+u,0,quiet=True,tolerance=1e-3); jit=rng.normal(0,s/np.sqrt(max(K.sum(),1)),2)/.0396
        for n in np.where((KIND==2)&(x>14)&(x<4081)&(y>14)&(y<2036))[0]:   # planted 28.52 mag stars, into the electrons, before anything else
            X,Y=x[n]+jit[0],y[n]+jit[1]; a,b_=int(round(X)),int(round(Y)); yy,xx=np.mgrid[-11:12,-11:12]; d[b_-11:b_+12,a-11:a+12]+=rng.poisson(np.maximum(map_coordinates(psf,[50+4*(yy+b_-Y),50+4*(xx+a-X)],order=1),0)*FL*T)
        for n in np.where((x>40)&(x<4055)&(y>40)&(y<2010))[0]:
            J=np.array([[x1[n]-x[n],x2[n]-x[n]],[y1[n]-y[n],y2[n]-y[n]]])/.5; out[n]=d[np.rint(y[n]+J[1,0]*gx+J[1,1]*gy).astype(int),np.rint(x[n]+J[0,0]*gx+J[0,1]*gy).astype(int)]
    np.save(f'ex/{e}.npy',out); json.dump(info,open(f'ex/{e}.json','w')); print(json.dumps(info),flush=True); h.close(); del D
print('EXTRACT-DONE',sys.argv[1])
