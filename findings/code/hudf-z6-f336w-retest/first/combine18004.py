"""combine the resampled GO 18004 visits (out/val.npy, out/wt.npy) pixel by pixel: median start, 4-sigma clipping (tolerance grows with the source), inverse-variance mean.  3 processes over row blocks.
usage: combine18004.py TAG [plant] ; env SKIP = visits left out, HALF = 0/1 to use every other visit.   plant: 400 point sources of the claimed total 28.52 mag at blank places added to every visit before clipping"""
import numpy as np,os,sys,glob,json,bottleneck as bn; from multiprocessing import Pool
F=sorted(glob.glob('dl/wht/*.full.fits')); V=[os.path.basename(f)[:9] for f in F]; N=4700; PX=.04; ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692
skip=set(os.environ.get('SKIP','').split(',')); use=[i for i,v in enumerate(V) if v not in skip]; H=os.environ.get('HALF'); use=use[int(H)::2] if H else use
def psf(dx,dy,h=30):
    o=(np.arange((2*h+1)*4)+.5)/4-.5-h; k=0
    for fr,sg in ((.77,.04/PX),(.23,.30/PX)): k=k+fr*np.outer(np.exp(-.5*((o-dy)/sg)**2).reshape(-1,4).mean(1),np.exp(-.5*((o-dx)/sg)**2).reshape(-1,4).mean(1))/(2*np.pi*sg*sg)
    return k
def job(r):
    val=np.load('out/val.npy',mmap_mode='r'); wt=np.load('out/wt.npy',mmap_mode='r'); a=np.array(val[use,r:r+100]); w=np.array(wt[use,r:r+100]); 
    if len(sys.argv)>2: a+=np.load('out/plant_img.npy',mmap_mode='r')[r:r+100]
    sg=1/np.sqrt(np.where(w>0,w,np.nan)); n0=np.isfinite(a).sum()
    for it in range(3):
        m=bn.nanmedian(a,0) if it==0 else bn.nansum(a*w,0)/np.maximum(np.where(np.isfinite(a),w,0).sum(0),1e-9)
        a=np.where(abs(a-m)<np.sqrt((3.5*sg)**2+(.8*m)**2),a,np.nan)
    w=np.where(np.isfinite(a),w,0); W=w.sum(0); return r,np.where(W>0,bn.nansum(a*w,0)/np.maximum(W,1e-9),np.nan).astype('f4'),np.where(W>0,1/np.sqrt(np.maximum(W,1e-9)),np.nan).astype('f4'),(w>0).sum(0).astype('i2'),n0,(w>0).sum()
if __name__=='__main__':
    import warnings; warnings.filterwarnings('ignore'); tag=sys.argv[1]
    if len(sys.argv)>2:
        b=np.load('out/blank.npz'); rng=np.random.default_rng(12); x,y=b['bx'],b['by']; k=(x>200)&(x<N-200)&(y>200)&(y<N-200); x,y=x[k],y[k]; P=[]
        for i in rng.permutation(len(x)):
            if all((x[i]-p[0])**2+(y[i]-p[1])**2>75**2 for p in P): P.append((x[i],y[i]))
            if len(P)==400: break
        S=np.zeros((N,N),'f4'); fl=10**(-.4*(28.52-ZP))
        for a,c in P: i,j=int(round(a)),int(round(c)); S[j-30:j+31,i-30:i+31]+=(fl*psf(a-i,c-j)).astype('f4')
        np.save('out/plant_img.npy',S); np.save('out/plant_xy.npy',np.array(P)); print('planted',len(P),'at',round(fl,4),'e-/s')
    M=np.zeros((N,N),'f4'); E=M.copy(); K=np.zeros((N,N),'i2'); n0=n1=0
    with Pool(3) as p:
        for r,m,e,k,a,b in p.imap_unordered(job,range(0,N,100)): M[r:r+100]=m; E[r:r+100]=e; K[r:r+100]=k; n0+=a; n1+=b
    np.savez(f'out/mosaic{tag}.npz',m=M,e=E,k=K); print(f'{len(use)} visits, clipped {1-n1/n0:.3%}, median visits in the core {np.median(K[1000:3700,1000:3700])}, zero point {ZP:.3f}, tag "{tag}"')
