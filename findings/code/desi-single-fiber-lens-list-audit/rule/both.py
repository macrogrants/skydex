"""Is there a real foreground galaxy as well? For each FALSE-REDSHIFT flag: chi2 gain from adding galaxy templates at the published foreground redshift to the one-object model at the corrected redshift, against 60 random foreground redshifts.
usage: both.py NPROC -> data/both.csv"""
import sys; sys.path.insert(0,'scripts')
import refit as R
from lib import *
from multiprocessing import Pool
import time
def gal(w,z):
    x,d,xe,cs=R.T[0]; e=np.r_[w-.4,w[-1]+.4]/(1+z); o=(w/(1+z)<x[0])|(w/(1+z)>x[-1]); out=[]
    for c in cs: q=np.diff(np.interp(e,xe,c))/np.diff(e); q[o]=0; out.append(q)
    return np.array(out)
def job(a):
    t,w,fl,iv,zf,zt,rc=a; fl=np.nan_to_num(fl); iv=np.where(np.isfinite(iv)&(w>3650)&(w<9790)&(abs(w-5578.9)>4),iv,0).astype(float); A=R.cont(w,zt); L=[R.lines(w,zt,s) for s in (1.5,3,7)]; c0=[R.fit(w,fl,iv,A,l) for l in L]; j=int(np.argmin(c0))
    g=lambda z:(c0[j]-R.fit(w,fl,iv,np.vstack([A,gal(w,z)]),L[j]))/rc
    rng=np.random.default_rng(int(t)%2**32); zz=[]; 
    while len(zz)<60:
        q=rng.uniform(.1,1.)
        if abs(q-zf)>.01 and abs(q-zt)>.01: zz.append(q)
    b=np.array([g(q) for q in zz]); return dict(TARGETID=t,gain=g(zf),rmed=np.median(b),rmax=b.max(),rank=int((b>=g(zf)).sum()))
if __name__=='__main__':
    k,S=load(); f=pd.read_csv('data/refit.csv'); f=f[f.dchi>25]; J=[(t,S[t][1],S[t][2],S[t][3],k.loc[t].Z,z,rc) for t,z,rc in zip(f.TARGETID,f.zt,f.rchi) if t in S]; t0=time.time()
    with Pool(int(sys.argv[1])) as p: d=pd.DataFrame(p.map(job,J,chunksize=1))
    d['NAME']=[k.loc[t].NAME for t in d.TARGETID]; d['Z']=[k.loc[t].Z for t in d.TARGETID]; d['BOTH']=(d['rank']==0)&(d.gain>25); d.to_csv('data/both.csv',index=False); print(len(d),round(time.time()-t0),'s; published redshift beats all 60 random ones and gains > 25:',d.BOTH.sum()); print(d.sort_values('gain').round(1).to_string())
