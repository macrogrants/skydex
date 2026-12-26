"""Published recipe, my own version (sep library, my own blank places).  Question: which settings reproduce BOTH the published galaxy signal (7.0 / 5.0 sigma) and the published blank-sky test (60 places, draws of ten: mean about -0.3 / -0.1, sd about 1.5, 2.3% / 1.8% above 3, 0.13% / 0.09% above 5)?
usage: recipe2.py f336w|f275w"""
import numpy as np, sep, sys, json, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy import ndimage as nd
S='WORK/second'; P='PILOT'; U=P+'/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_%s_v2.0_%s.fits'
b=sys.argv[1]; Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); off=Z['off']; cd=np.cos(np.radians(-27.7833)); rng=np.random.default_rng(77)
I=np.nan_to_num(np.array(fits.open(U%(b,'drz'),memmap=True)[0].data,'f4')); hd=fits.getheader(U%(b,'drz')); w=WCS(hd,naxis=2); w.sip=None; r=np.array(fits.open(U%(b,'rms'),memmap=True)[0].data,'f4'); lim=1.25*np.median(r[(r>0)&(r<1)][::50])
pos=np.array(w.all_world2pix(Z['ra']-off[0]/3600/cd,Z['dec']-off[1]/3600,0)).T; g0=pos[slice(*NM['grid'])].reshape(10,25,2)[:,12]; n=41; yy,xx=np.mgrid[-n:n+1,-n:n+1]; R=np.hypot(xx,yy); C=R<=5; AP=C.astype('f8')
def cut(p,lim=lim): x,y=int(round(p[0])),int(round(p[1])); c=I[y-n:y+n+1,x-n:x+n+1]; q=r[y-n:y+n+1,x-n:x+n+1]; return c.astype('f8') if c.shape==(83,83) and (q>0).all() and (q<lim).all() else None
Gal=[c for c in (cut(p,1e9) for p in g0) if c is not None]; B=[c for c in (cut(p) for p in pos[slice(*NM['blank'])][:4000]) if c is not None][:400]; print(b,len(Gal),'galaxies',len(B),'blank places',flush=True); del I,r
fl=hd['PHOTFLAM']/1e-20; OK=(R>12)&(abs(xx)<35)&(abs(yy)<35); oy,ox=np.where(OK); K3=np.array([[1,2,1],[2,4,2],[1,2,1]],'f4')
def seg(c,thr,k):
    c=c.copy(order='C'); bg=sep.Background(c,bw=64,bh=64); d=c-bg; return sep.extract(d,thr,err=bg.globalrms,minarea=6,filter_kernel=k,filter_type='conv',segmentation_map=True)[1]
def clean(c,s,rn):
    m=(s>0)&~C; free=(s==0)&~C; f=c.copy()
    for l in np.unique(s[m]): k=(s==l)&m; a=nd.binary_dilation(k,iterations=4)&free; v=c[a] if a.sum()>7 else c[free]; f[k]=rn.choice(v,k.sum())
    v=f[~C]; mm=v.mean(); 
    for _ in range(3): q=v[abs(v-np.median(v))<3*v.std()]; mm=q.mean()
    return f-mm
KA=AP[n-6:n+7,n-6:n+7]
amap=lambda f:nd.convolve(f,KA,mode='nearest')
def sn(A):
    i=rng.integers(0,len(oy),200); q=A[oy[i],ox[i]]; q=q[abs(q-np.median(q))<3.5*q.std()]; return (A[n,n]-q.mean())/q.std(),(A[n,n]-q.mean())*fl
for nm,thr,k in (('no filter',.8,None),('default filter',.8,K3),('default filter',.5,K3)):
    sg=[seg(c,thr,k) for c in Gal]; sb=[seg(c,thr,k) for c in B]; g=np.array([sn(amap(np.mean([clean(c,s,rng) for c,s in zip(Gal,sg)],0))) for _ in range(30)]); F=np.array([amap(clean(c,s,rng)) for c,s in zip(B,sb)],'f4'); frac=np.mean([((s>0)&~C).mean() for s in sb]); hit=np.array([(s[C]>0).any() for s in sb])
    allz=np.array([sn(F[rng.choice(len(F),10,replace=False)].mean(0))[0] for _ in range(3000)])
    # the paper's own design: 60 places, many draws of ten
    M=[]; 
    for _ in range(150): ids=rng.choice(len(F),60,replace=False); z=np.array([sn(F[rng.choice(ids,10,replace=False)].mean(0))[0] for _ in range(60)]); M.append((z.mean(),z.std(),(z>3).mean()))
    M=np.array(M); cl=np.where(~hit)[0]; zc=np.array([sn(F[rng.choice(cl,10,replace=False)].mean(0))[0] for _ in range(1500)]) if len(cl)>=20 else np.array([np.nan])
    print(f'{nm} {thr}: masked {frac:.1%} | galaxies {g[:,0].mean():+.1f} sigma {g[:,1].mean():+.2f}e-20 | blank {allz.mean():+.2f} +- {allz.std():.2f}, >3 {np.mean(allz>3):.1%} >5 {np.mean(allz>5):.2%} | design of 60: mean ranges {np.percentile(M[:,0],[1,50,99]).round(2)}, sd {np.median(M[:,1]):.2f} | places with an undetected centre {len(cl)}: {zc.mean():+.2f} +- {zc.std():.2f}, >3 {np.mean(zc>3):.2%}',flush=True)
print('R-DONE')
