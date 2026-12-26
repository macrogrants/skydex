"""One object or two? chi2(two redshifts) - chi2(one redshift) for each spectrum. usage: refit.py N_PROC [shuffle_seed] ; writes data/refit[_sN].csv"""
import sys,os; os.environ['OMP_NUM_THREADS']='1'; sys.path.insert(0,'scripts')
from lib import *
from astropy.io import fits
from multiprocessing import Pool
import time
def tm(f):
    h=fits.open(f)[0]; d=np.asarray(h.data,float); x=h.header['CRVAL1']+h.header['CDELT1']*np.arange(d.shape[1]); x=10**x if h.header.get('LOGLAM',0) else x; dx=np.gradient(x); return x,d,np.r_[x-dx/2,x[-1]+dx[-1]/2],np.c_[np.zeros(len(d)),np.cumsum(d*dx,1)]
T=[tm('data/tmpl/rrtemplate-GALAXY-None-v2.6.fits'),tm('data/tmpl/rrtemplate-QSO-LOZ-v1.1.fits')]
if __name__=='__main__': print([(t[0][0],t[0][-1],t[1].shape,np.median(np.diff(t[0]))) for t in T])
def cont(w,z):
    out=[]
    for x,d,xe,cs in T:
        e=np.r_[w-.4,w[-1]+.4]/(1+z); o=(w/(1+z)<x[0])|(w/(1+z)>x[-1])
        for c in cs: q=np.diff(np.interp(e,xe,c))/np.diff(e); q[o]=0; out.append(q)
    t=np.linspace(-1,1,len(w)); out+=[np.ones_like(t),t,t*t,(w>5780)*1.,(w>7570)*1.]; return np.array(out)
def gl(w,l,s): return np.exp(-.5*((w-l)/s)**2)
def fit(w,fl,iv,A,E):
    """A: free-sign rows, E: rows with amplitude >=0. returns chi2, line amplitudes"""
    X=np.vstack([A,E]) if len(E) else A; nA=len(A); n=np.sqrt((X*X*iv).sum(1)); g=n>1e-6; X=X[g]/n[g][:,None]; isE=(np.arange(len(g))>=nA)[g]; N=(X*iv)@X.T; b=(X*iv)@fl; act=np.ones(len(X),bool); yy=(fl*fl*iv).sum()
    for _ in range(12):
        i=np.where(act)[0]; c=np.linalg.solve(N[np.ix_(i,i)]+1e-7*np.eye(len(i)),b[i]); bad=isE[i]&(c<0)
        if not bad.any(): break
        act[i[bad]]=False
    return yy-2*c@b[i]+c@N[np.ix_(i,i)]@c
def lines(w,z,wd,skip=None):
    r=[]
    for n,l in {**M,'CIII]':1908.7,'MgII':2799.5,'[NII]6550':6549.9}.items():
        L=l*(1+z)
        if 3650<L<9790 and not (skip and near(L,skip,350)):
            if n=='[OII]': r+=[gl(w,3727.1*(1+z),wd),gl(w,3729.9*(1+z),wd)]
            else: r.append(gl(w,L,wd*(4 if n in('CIII]','MgII') else 1)))
    return np.array(r).reshape(-1,len(w))
def job(a):
    t,w,fl,iv,z,zb,zreal=a; fl=np.nan_to_num(fl); iv=np.where(np.isfinite(iv)&(w>3650)&(w<9790)&(abs(w-5578.9)>4),iv,0).astype(float); lam=OII*(1+zb)
    if zreal>0: iv=np.where(abs(w-OII*(1+zreal))<14,0,iv)   # shuffled control: hide the real claimed line, which neither model would know about
    # two objects: best of 3 line widths at each redshift
    cA=cont(w,z); two=min(fit(w,fl,iv,cA,np.vstack([lines(w,z,s1),lines(w,zb,s2)])) for s1 in (1.5,3,7) for s2 in (1.5,3))
    dof=(iv>0).sum(); best=(-1e9,'',0); selfd=None
    for n,L in [('self@zbg',OII)]+[(n,l) for n,l in {**M,'MgII':2799.5}.items() if n!='[OII]']:
        zt=lam/L-1
        if zt<.001 or near(1+zt,1+z,500): continue
        cB=cont(w,zt); one=min(fit(w,fl,iv,cB,lines(w,zt,s)) for s in (1.5,3,7)); d=two-one
        if n=='self@zbg': selfd=d
        if d>best[0]: best=(d,n,zt,one)
    rc=max(1,min(two,best[3] if len(best)>3 else two)/dof); return dict(TARGETID=t,two=two,dof=dof,rchi=rc,dchi=best[0]/rc,line=best[1],zt=best[2],dself=selfd/rc if selfd is not None else np.nan)
if __name__=='__main__':
    k,S=load(); I=list(S); zb=np.array([k.loc[t].BGRND_Z for t in I]); z=np.array([k.loc[t].Z for t in I]); sfx=''; zr=np.zeros(len(I))
    if len(sys.argv)>2:
        rng=np.random.default_rng(int(sys.argv[2])); b=zb[rng.permutation(len(I))]; g=(b>z+.03)&(abs(b-zb)>.003); I=[i for i,q in zip(I,g) if q]; z=z[g]; zr=zb[g]; zb=b[g]; sfx='_s'+sys.argv[2]
    J=[(t,S[t][1],S[t][2],S[t][3],a,b,c) for t,a,b,c in zip(I,z,zb,zr)]; t0=time.time()
    with Pool(int(sys.argv[1])) as p: R=p.map(job,J,chunksize=4)
    d=pd.DataFrame(R); d['zb_used']=zb; d.to_csv(f'data/refit{sfx}.csv',index=False); print(len(d),round(time.time()-t0),'s'); print(d.dchi.describe(percentiles=[.5,.9,.99])); print((d.dchi>0).mean(),(d.dchi>25).mean())
