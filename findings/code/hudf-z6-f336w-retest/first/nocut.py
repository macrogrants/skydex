# nocut.py: first reduction: only catalogued sources avoided (0.8 arcsec), sources found in the mosaic itself NOT dropped
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import circ
import numpy as np,json
from scipy import ndimage as nd; from scipy.spatial import cKDTree; from astropy.wcs import WCS; from astropy.io import fits
T='WORK'; N=4700; PX=.04; cd=np.cos(np.radians(27.7833)); rng=np.random.default_rng(5); ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692
G=WCS(naxis=2); G.wcs.ctype=['RA---TAN','DEC--TAN']; G.wcs.crval=[53.1606,-27.7833]; G.wcs.crpix=[N/2+.5,N/2+.5]; G.wcs.cdelt=[-PX/3600,PX/3600]
z=np.load(T+'/out/native_main.npz'); w=z['w']; rel=(w/np.nanpercentile(w[1500:3200,1500:3200],98)).astype('f4'); del w; im=np.nan_to_num(z['m']).astype('f4'); im[~(rel>.02)]=0; cor=nd.binary_erosion(rel>.5,iterations=10); del rel; ok=np.ones(im.shape,bool)
src=np.load(T+'/second/targets.npz')['src']; sx,sy=G.wcs_world2pix(53.1606+src[:,0]/3600/cd,-27.7833+src[:,1]/3600,0); tr=cKDTree(np.c_[sx,sy]*PX)
yy,xx=np.where(cor[::9,::9]); yy=yy*9+rng.uniform(0,8,len(yy)); xx=xx*9+rng.uniform(0,8,len(xx)); k=tr.query(np.c_[xx,yy]*PX)[0]>.8; x,y=xx[k],yy[k]
b=np.load(T+'/out/blank_main.npz'); tb=cKDTree(np.c_[b['bx'],b['by']]); ten=np.array(json.load(open(T+'/out/ten_xy.json'))); use=[1,2,3,5,6,7,8,9]; cl=10**(-.4*(28.52-ZP))*.86*.995
B=circ(im,ok,b['bx'],b['by'],.3/PX)[0]
def net(px,py,s=0): return circ(im,ok,px,py,.3/PX)[0]-np.concatenate([np.median(B[tb.query(np.c_[px[i:i+5000],py[i:i+5000]],k=60+s)[1][:,s:]],1) for i in range(0,len(px),5000)])
c=net(b['bx'],b['by'],1)/cl; m0=np.median(c); g=net(*ten[use].T)/cl-m0; v=net(x,y)/cl-m0; print('with the cut',len(c),'error',round(c.std()/8**.5,3),'galaxies',np.round(g,2),'mean',round(g.mean(),3))
e=v.std()/8**.5; t=np.concatenate([rng.choice(v,(200000,8)).mean(1) for _ in range(10)]); print(f'no cut: N={len(v)} error {e:.3f} -> {(1-g.mean())/e:.1f} sigma, with the published error {(1-g.mean())/np.hypot(e,.13816):.1f}; stacks+published as faint {np.mean(t+1<=g.mean()):.6f}; blank stacks reaching the published {np.mean(t>=1):.4f}; brightest {np.round(np.sort(v)[-8:],1)} faintest {np.round(np.sort(v)[:5],1)}')
s=np.array([rng.choice(v,4826,replace=False).std()/8**.5 for _ in range(2000)]); print('error from 4,826 of them, 5/50/95 per cent',np.round(np.percentile(s,[5,50,95]),3))
