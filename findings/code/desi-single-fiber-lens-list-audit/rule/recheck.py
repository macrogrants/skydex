"""Recheck of the rule with separately written code (it imports nothing from the other scripts in this folder; same conditions, thresholds and Redrock templates; its own fits, its own random draws, 20 scrambled patterns per row), on the 245 unseen rows above 0.9.
Written and run on 2026-12-26, after the results were known. Run it from the working folder that holds data/ (list, spectra, templates), like the other scripts.
usage: recheck.py path/to/rows.csv share nshare -> recheck_{share}.csv ; column `mine` is the column `recheck` of rows.csv"""
import os,sys; os.environ['OMP_NUM_THREADS']='1'; import warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,glob,time
from astropy.io import fits
from scipy.optimize import nnls
from scipy.ndimage import median_filter
c=299792.458; T=''; sh,N=int(sys.argv[2]),int(sys.argv[3])
A=pd.read_csv(sys.argv[1]); U=A[(A['sample']=='unseen')&(A.p_lens>.9)].iloc[sh::N].set_index('targetid'); k=pd.read_parquet(T+'data/cat.parquet').set_index('TARGETID')
S={}
for f in sorted(glob.glob(T+'data/spec/chunk_*.npz')):
    z=np.load(f); ids=z['specid'].astype('int64')
    if not np.isin(ids,U.index).any(): continue
    w=z['wave'].astype(float)
    for i in np.where(np.isin(ids,U.index))[0]:
        t=int(ids[i]); r=k.loc[t]; q=(int(str(z['survey'][i])==str(r.SURVEY).strip())+int(str(z['program'][i])==str(r.PROGRAM).strip()),float(np.median(z['ivar'][i])))
        if t not in S or q>S[t][0]: S[t]=(q,w,z['flux'][i].astype(float),z['ivar'][i].astype(float),z['model'][i].astype(float))
def tmpl(f):
    h=fits.open(T+'data/tmpl/'+f)[0]; d=np.asarray(h.data,float); x=h.header['CRVAL1']+h.header['CDELT1']*np.arange(d.shape[1]); return (10**x if h.header.get('LOGLAM',0) else x),d
G=tmpl('rrtemplate-GALAXY-None-v2.6.fits'); Q=tmpl('rrtemplate-QSO-LOZ-v1.1.fits')
V=dict(NeV1=3346.8,NeV2=3426.9,OII=3728.6,NeIII=3869.9,NeIIIb=3968.9,Hd=4102.9,Hg=4341.7,OIIIa=4364.4,HeII=4687.0,Hb=4862.7,O3b=4960.3,O3a=5008.2,HeI=5877.2,OI=6302.0,Ha=6564.6,N2=6585.3,S2a=6718.3,S2b=6732.7,Ar3=7137.8,S3a=9071.1,S3b=9533.2)
UNMASK=[3346.8,3426.9,3771.7,3799.0,3836.5,3889.8,4027.3,4069.7,4077.5,4102.9,4472.7,4687.0,4712.6,4741.5,4923.3,5160.3,5200.5,5413.0,5519.2,5539.4,5722.3,5877.2,6088.7,6313.8,6376.3,6680.0,7067.1,7137.8,7321.5,7332.0,7379.9,7753.2,8448.7,8500.4,8544.4,8581.1,8619.3,8664.5,8752.9,8865.2,9017.4,9071.1,9231.5,9533.2]
MASKED=[3728.6,4341.7,4364.4,4862.7,4960.3,5008.2,6302.0,6365.5,6549.9,6564.6,6585.3,6718.3,6732.7,3869.9,3968.9]; FG=UNMASK+MASKED
def samp(tp,w,z):     # pixel-averaged template by cumulative trapezoid sum
    x,d=tp; cu=np.c_[np.zeros(len(d)),np.cumsum((d[:,1:]+d[:,:-1])/2*np.diff(x),1)]; e=np.r_[w-.4,w[-1]+.4]/(1+z); o=np.array([np.diff(np.interp(e,x,q))/np.diff(e) for q in cu]); o[:,(w/(1+z)<x[0])|(w/(1+z)>x[-1])]=0; return o
def cont(w,z,qso=True):
    u=np.linspace(-1,1,len(w)); L=[samp(G,w,z)]+([samp(Q,w,z)] if qso else []); return np.vstack(L+[np.array([u*0+1,u,u*u,(w>5780)*1.,(w>7570)*1.])])
def em(w,z,s):
    o=[]
    for n,l in {**V,'C3':1908.7,'Mg2':2799.5,'N2b':6549.9}.items():
        L=l*(1+z)
        if not 3650<L<9790: continue
        if n=='OII': o+=[np.exp(-.5*((w-a*(1+z))/s)**2) for a in (3727.1,3729.9)]
        else: o.append(np.exp(-.5*((w-L)/(s*(4 if n in('C3','Mg2') else 1)))**2))
    return np.array(o).reshape(-1,len(w))
def chi2(fl,iv,free,pos):
    s=np.sqrt(iv); M=np.vstack([free,pos]); n=np.sqrt((M*M*iv).sum(1)); g=n>1e-6; nf=len(free); isf=np.arange(len(M))<nf; M=(M[g]/n[g][:,None]*s).T; isf=isf[g]; y=fl*s
    q,_=np.linalg.qr(M[:,isf]); u,sv,_=np.linalg.svd(M[:,isf],full_matrices=False); q=u[:,sv>1e-6*sv[0]]; yr=y-q@(q.T@y); P=M[:,~isf]; P=P-q@(q.T@P)
    if P.shape[1]==0: return yr@yr
    B=P.T@P+1e-9*np.eye(P.shape[1]); R=np.linalg.cholesky(B).T; b=np.linalg.solve(R.T,P.T@yr); a,_=nnls(R,b,maxiter=2000); return yr@yr-2*a@(P.T@yr)+a@(P.T@P)@a
near=lambda a,b,v:abs(a/b-1)*c<v
def snspec(w,y,iv,s=2.):   # matched filter S/N at each pixel, noise scaled to the local scatter
    n=10; x=np.arange(-n,n+1)*(w[1]-w[0]); g=np.exp(-.5*(x/s)**2); a=np.convolve(y*iv,g,'same'); b=np.convolve(iv,g*g,'same'); q=np.where(b>0,a/np.sqrt(np.where(b>0,b,1)),0); q=q-pd.Series(q).rolling(601,center=True,min_periods=100).median().values; m=1.4826*pd.Series(abs(q)).rolling(601,center=True,min_periods=100).median().values; return q/np.maximum(m,1)
def pk(w,q,iv,L,v):
    if not 3680<L<9760: return None
    m=abs(w-L)<=max(L*v/c,1.)
    n=abs(w-L)<12
    return float(q[m&(iv>0)].max()) if (iv[m]>0).mean()>=.5 and (iv[n]>0).mean()>.7 else None
PN=('OII','NeIII','Hg','Hb','O3b','O3a','Ha','N2','S2a','S2b')
def pair(w,q,iv,lam,zf,fac):
    best=(0,None,None,0,0); fg=[l*(1+zf) for l in FG]; sc=pk(w,q,iv,lam,150)
    for n in ('Ha','O3a','N2','O3b','Hb'):
        zt=lam/V[n]-1
        if zt<.0005 or near(1+zt,1+zf,500): continue
        d={}; raw={}
        for a in PN:
            x=V[a]*fac.get(a,1.)*(1+zt)
            if near(x,lam,300): continue
            s=pk(w,q,iv,x,150); raw[a]=s
            if s is not None and not any(near(x,f,250) for f in fg): d[a]=s
        if n in('O3b',) and raw.get('O3a') is not None and raw['O3a']<4: continue
        if n=='N2' and raw.get('Ha') is not None and raw['Ha']<3: continue
        if n=='Hb' and raw.get('Ha') is not None and raw['Ha']<4: continue
        if n=='O3a' and sc is not None and sc>12 and raw.get('O3b') is not None and raw['O3b']<2.5: continue
        v=np.array(list(d.values())) if d else np.zeros(1); t=(np.minimum(v[v>=3],8)**2).sum()
        if t>best[0]: best=(t,n,zt,int((v>=4).sum()),int((v>=3).sum()))
    return best
out=[]; t0=time.time()
for t in U.index:
    _,w,fl,iv,mo=S[t]; r=U.loc[t]; zf,zb=k.loc[t].Z,k.loc[t].BGRND_Z; lam=3728.6*(1+zb); ok=np.isfinite(fl)&np.isfinite(iv)&(w>3650)&(w<9790)&(abs(w-5578.9)>4); iv=np.where(ok,iv,0.); fl=np.nan_to_num(fl); mo=np.nan_to_num(mo)
    # part 1
    res=fl-mo; q=snspec(w,res-median_filter(res,151),iv); qf=snspec(w,fl-median_filter(fl,151),iv); bg=[l for l in (3869.9,4341.7,4862.7,4960.3,5008.2) if (s:=pk(w,q,iv,l*(1+zb),200)) is not None and s>=4 and not any(near(l*(1+zb),f*(1+zf),300) for f in FG)]
    ref=6564.6 if 6564.6*(1+zf)<9760 else 5008.2; R=pk(w,qf,iv,ref*(1+zf),200); base=fl-median_filter(fl,151); amp=lambda L:base[abs(w-L)<3].max() if (abs(w-L)<3).any() else 0
    line=any(near(lam,l*(1+zf),200) for l in UNMASK) and R is not None and R>=20 and amp(lam)<amp(ref*(1+zf)) and len(bg)<2
    # part 3
    b=pair(w,q,iv,lam,zf,{}); pub=[l for l in (3869.9,4341.7,4862.7,4960.3,5008.2) if (s:=pk(w,q,iv,l*(1+zb),150)) is not None and s>=4 and not any(near(l*(1+zb),f*(1+zf),250) for f in FG)]; pr=b[3]>=1 and b[4]>=2 and not pub
    rng=np.random.default_rng(int(t)%2**31+5); ns=0
    for d in range(20):
        x=pair(w,q,iv,lam,zf,{a:1+rng.uniform(.006,.04)*rng.choice([-1,1]) for a in PN}); ns+=x[3]>=1 and x[4]>=2 and not pub
    # part 2
    cA=cont(w,zf); two=min(chi2(fl,iv,cA,np.vstack([em(w,zf,a),em(w,zb,s)])) for a in (1.5,3,7) for s in (1.5,3)); one=(1e99,None,None,None)
    for n,l in {**V,'Mg2':2799.5}.items():
        zt=lam/l-1
        if zt<.001 or near(1+zt,1+zf,500): continue
        cB=cont(w,zt)
        for s in (1.5,3,7):
            x=chi2(fl,iv,cB,em(w,zt,s))
            if x<one[0]: one=(x,n,zt,s)
    rc=max(1,min(two,one[0])/(iv>0).sum()); D=(two-one[0])/rc; fgp=None; ga=gm=np.nan
    if D>25:
        cB=cont(w,one[2]); E=em(w,one[2],one[3]); g=lambda z:(one[0]-chi2(fl,iv,np.vstack([cB,samp(G,w,z)]),E))/rc; ga=g(zf); zz=[]
        while len(zz)<60:
            x=rng.uniform(.1,1)
            if abs(x-zf)>.01 and abs(x-one[2])>.01: zz.append(x)
        gm=max(g(x) for x in zz); fgp=ga>gm and ga>25 and ga>1.5*gm
    cl='foreground-line' if line else 'one-object' if D>25 and not fgp else 'other-galaxy-line' if pr else 'none'
    out.append(dict(name=r['name'],targetid=t,mine=cl,mine_z=one[2] if cl=='one-object' else b[2] if cl=='other-galaxy-line' else np.nan,theirs=r.rule,theirs_z=r.rule_z,second=r.second,line=line,D=D,one_z=one[2],gain=ga,gmax=gm,read=b[1],n4=b[3],n3=b[4],npub=len(pub),pair_ok=pr,scr=ns)); print(len(out),round(time.time()-t0),r['name'],cl,r.rule,flush=True)
pd.DataFrame(out).to_csv(f'recheck_{sh}.csv',index=False)
