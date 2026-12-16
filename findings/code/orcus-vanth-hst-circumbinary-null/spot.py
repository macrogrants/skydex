"""Post hoc, small-sample FLT-level validation. Does not alter the input files."""
from pathlib import Path
import tempfile,os,contextlib,io
import numpy as np
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
import twist as tw
from reduce import reduce

# Use separated tracks to avoid simulating crowded satellite systems.
def batch(seed,sense):
    rng=np.random.default_rng(seed); tracks=[];positions=[]
    for b,mag in zip(tw.bins,[8.5,8.6,8.7,8.7,8.6]):
        inner=b[0]*1000/tw.step
        if tracks: inner=max(inner,tracks[-1][0]+17)
        r=rng.uniform(inner,b[1]*1000/tw.step)
        for phase in rng.uniform(0,2*np.pi)+np.arange(6)*2*np.pi/6:
            path=np.array([tw.loc(k,r,phase,sense) for k in range(6)])
            assert all(np.linalg.norm(path-prior,axis=1).min()>15 for prior in positions)
            positions.append(path);tracks.append((r,phase,mag,b))
    def insert(h,k):
        im=h[1].data;hdr=h[0].header;w=WCS(h[1].header,h)
        # Existing exposure centroids used ONLY to place implants. Refit on each modified exposure.
        center=centers[k][np.argmin(abs(centers[k][:,5]-hdr['EXPSTART']))][:2]
        ra,dec=w.all_pix2world(*center,0);mas=tw.step/tw.scale[k]
        tmid=(hdr['EXPSTART']+hdr['EXPEND'])/2
        internal=tmid-tw.T[k];r,ph,mag=np.array([a[:3] for a in tracks]).T
        X,Y=tw.loc(k,r,ph+sense*internal*86400*np.sqrt(tw.G*tw.M/(tw.step*r)**3),sense)
        u,v=w.all_world2pix(ra+X*mas/3.6e6/np.cos(np.deg2rad(dec)),dec+Y*mas/3.6e6,0,tolerance=1e-6)
        x,y=np.rint(center).astype(int);i,j=np.mgrid[-8:9,-8:9]
        core=im[y-8:y+9,x-8:x+9].astype(float)-np.median(im)
        core[np.hypot(j+x-center[0],i+y-center[1])>6]=0
        # Same native detector PSF at each position, translated by subpixel shifts.
        for x1,y1,dm in zip(u,v,mag):
            ix,iy=round(x1),round(y1)
            a=map_coordinates(core,[8+i+(iy-y1)+(center[1]-y),8+j+(ix-x1)+(center[0]-x)],order=3).clip(min=0)
            a*=core.sum()/a.sum()
            im[iy-8:iy+9,ix-8:ix+9]+=rng.poisson(a*10**(-dm*.4))
    with contextlib.redirect_stdout(io.StringIO()):
        for k in range(6):reduce(k,insert)
        data=[tw.prep(k) for k in range(6)]
        for b in tw.bins:tw.search(data,b,sense,True)
    for r,ph,m,b in tracks:
        l,dr,nr,nt=tw.grid(b);ir=int((r-l)/dr);ip=round(ph*nt/(2*np.pi))
        with np.load('map%d_%d.npz'%(sense,b[0])) as f:
            keep=(f['z']>=6)&f['ok']
            ok=keep[max(0,ir-1):ir+2,(np.arange(-1,2)+ip)%nt].any()
        print(seed,sense,b[0]*1000,r*tw.step,ph,m,int(ok),sep=',',flush=True)

if __name__=='__main__':
    root=Path.cwd();centers=[np.load('visit%d.npz'%k)['info'] for k in range(6)]
    print('seed,sense,lower_km,radius_km,phase,dm,recovered',flush=True)
    with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
        for f in root.glob('*flt.fits'):Path(f.name).symlink_to(f)
        for i in range(12):batch(9060+i,(-1)**i)
