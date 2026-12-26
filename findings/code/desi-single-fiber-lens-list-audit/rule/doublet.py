"""Independent check, not used by any rule: is the claimed line a close pair ([O II] 3727.1 + 3729.9 at the claimed redshift) or a single line? Fit of the residual (flux - Redrock model) within 25 A: one Gaussian against two Gaussians of equal width with the [O II] separation and a ratio between 0.7 and 1.5 (3730/3727); same number of free parameters apart from the ratio. D = chi2(single) - chi2(pair); D > 0 favours [O II]. -> data/doublet.csv"""
import sys,os; os.environ['OMP_NUM_THREADS']='1'; sys.path.insert(0,'scripts')
from lib import *
import time; t0=time.time(); T=[]
for i in (0,1,2,3,7):
    k,S=load(f'data/shard_{i}')
    for t in S:
        q,w,fl,iv,mo,z1=S[t]; z=float(k.loc[t].BGRND_Z); lam=OII*(1+z); m=(abs(w-lam)<25)&(iv>0)
        if m.sum()<35: continue
        x=w[m]; y=(fl-mo)[m]; v=iv[m]; s=np.sqrt(v); C0=np.array([np.ones(m.sum()),(x-lam)/25]); sep=2.784*(1+z); best={'1':(1e99,),'2':(1e99,)}
        for sg in np.r_[.7:3:.2,3.:8.1:.5]:
            for c in np.arange(-5,5.01,.4):
                g=lambda u:np.exp(-.5*((x-u)/sg)**2)
                mods=[('1',0,g(lam+c))]+[('2',r,g(lam+c-sep*r/(1+r))+r*g(lam+c+sep/(1+r))) for r in (.7,.9,1.1,1.3,1.5)]
                for n,r,p in mods:
                    X=np.vstack([p,C0]).T*s[:,None]; a,_,_,_=np.linalg.lstsq(X,y*s,rcond=None); c2=((y*s-X@a)**2).sum()
                    if a[0]>0 and c2<best[n][0]: best[n]=(c2,sg,r,c,a[0])
        n0=np.vstack([C0]).T*s[:,None]; a0=np.linalg.lstsq(n0,y*s,rcond=None)[0]; c0=((y*s-n0@a0)**2).sum(); T.append(dict(TARGETID=t,D=best['1'][0]-best['2'][0],w1=best['1'][1] if len(best['1'])>1 else np.nan,w2=best['2'][1] if len(best['2'])>1 else np.nan,gain=c0-min(best['1'][0],best['2'][0]),npix=int(m.sum()))); 
    print(i,len(T),round(time.time()-t0),'s',flush=True)
d=pd.DataFrame(T); d.to_csv('data/doublet.csv',index=False)
