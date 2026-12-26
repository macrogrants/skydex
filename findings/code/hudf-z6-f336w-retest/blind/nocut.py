# nocut.py: error of the eight-galaxy mean when blank places that hold a clear source are kept, for three ways to keep away from catalogued sources; how stable is it?
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import *
from scipy.spatial import cKDTree
names,gx,gy=gal(); C=cat(); rng=np.random.default_rng(11); px=.03; X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']; q=np.load(B+'out/new.npz'); Z=float(q['Z']); cov=q['cov']; n=int(cov.sum())
im=np.asarray(np.load(B+'work/final.npy',mmap_mode='r')); w=np.load(B+'work/final_wht.npy',mmap_mode='r'); wm=np.median(w[::7,::7][w[::7,::7]>.5*np.percentile(w[::7,::7],99)]); ok=np.array(w>.02*wm); deep=np.array(w>.5*wm); mask=np.asarray(np.load(B+'work/newmask.npy',mmap_mode='r'))
o,_=measure(im,ok,mask,gx-X0,gy-Y0,px); P,M=12.24,njy(o[.3][0],Z)[cov].mean()
def px30(ra,de): x,y=sky2p30(ra-0.063/3600/np.cos(np.radians(de)),de+0.262/3600); return x-X0,y-Y0
S='WORK/second/'; T=np.load(S+'targets.npz'); nm=json.load(open(S+'names.json')); a,b=nm['blank']; sx,sy=px30(T['ra'][a:b],T['dec'][a:b])
cd=np.cos(np.radians(-27.7833)); src=T['src']; jx,jy=px30(53.1606+src[:,0]/3600/cd,-27.7833+src[:,1]/3600); tree=cKDTree(np.c_[jx,jy])
def run(lab,x,y,sets=0):
    k=(x>5)&(y>5)&(x<NX-6)&(y<NY-6); x,y=x[k],y[k]; k=deep[(y+.5).astype(int),(x+.5).astype(int)]; x,y=x[k],y[k]; r_,rs=measure(im,ok,mask,x,y,px,(.3,)); g=np.isfinite(rs)&(r_[.3][1]>.98); v=njy(r_[.3][0][g],Z); x,y=x[g],y[g]; m=circ(im,mask,x,y,.3/px)[1]==0; e=v.std()/n**.5; t=np.concatenate([rng.choice(v,(200000,n)).mean(1) for _ in range(10)])
    print(f'{lab}: N={len(v)}, dropped by the cut on the page {np.sum(~m)}; error with all {e:.2f} nJy -> {(P-M)/e:.1f} sigma ({(P-M)/np.hypot(e,.13816*P):.1f}); with the cut {v[m].std()/n**.5:.2f}; stacks+published as faint as the galaxies {np.mean(t+P<=M):.7f}; blank stacks reaching the published light {np.mean(t>=P):.4f}; brightest {np.round(np.sort(v)[-8:])}; faintest {np.round(np.sort(v)[:5],1)}',flush=True)
    if sets: s=np.array([rng.choice(v,4826,replace=False).std()/n**.5 for _ in range(2000)]); print('   error from 4,826 of these places: 5, 50, 95 per cent',np.round(np.percentile(s,[5,50,95]),2),'-> sigma',np.round((P-M)/np.percentile(s,[95,50,5]),1))
run('places of the second reduction, in the blind image',sx,sy)
X=rng.uniform(5,NX-6,600000); Y=rng.uniform(5,NY-6,600000); d=tree.query(np.c_[X,Y])[0]*.03; k=d>.8; print('share of places left',k.mean()); X,Y=X[k][:100000],Y[k][:100000]; run('0.8 arcsec from every Hubble and JWST source',X,Y,1)
u=cKDTree(np.c_[C['X']-1-X0,C['Y']-1-Y0]); X=rng.uniform(5,NX-6,400000); Y=rng.uniform(5,NY-6,400000); k=u.query(np.c_[X,Y])[0]*.03>.6; run('0.6 arcsec from every Hubble source (the rule of this reduction)',X[k][:100000],Y[k][:100000],1)
