"""Find tracklet pairs consistent with a common distant orbit via heliocentric(r) transform."""
import sys; sys.path.insert(0,'code')
import numpy as np, pandas as pd, erfa
from scipy.spatial import cKDTree
from orbfit import K
from common import unit
def bary_dir(E,u,r):
    b=(E*u).sum(1); disc=b*b-((E*E).sum(1)-r*r)
    ok=disc>0
    delta=-b+np.sqrt(np.where(ok,disc,1))
    P=E+delta[:,None]*u
    return P/r,ok
def find_pairs(t,rgrid,tmax=400.,tmin=0.6,sig_as=0.3,verbose=True):
    n=len(t)
    t0=t.t0.values;t1=t.t1.values;tm=0.5*(t0+t1);dt=t1-t0
    tt=lambda m:erfa.epv00(2400000.5,m+69.184/86400.)[1]['p']
    E0=tt(t0);E1=tt(t1)
    u0=unit(t.ra0.values,t.dec0.values);u1=unit(t.ra1.values,t.dec1.values)
    sigw=np.radians(sig_as*1.414/3600)/dt          # rad/day
    best={}
    for r in rgrid:
        th0,ok0=bary_dir(E0,u0,r);th1,ok1=bary_dir(E1,u1,r)
        thm=th0+th1;thm/=np.linalg.norm(thm,axis=1)[:,None]
        w=(th1-th0)/dt[:,None]
        wmax=1.45*K*r**-1.5
        ok=ok0&ok1&(np.linalg.norm(w,axis=1)<wmax+3*sigw)
        idx=np.where(ok)[0]
        tolpar=0.013/r*2.0   # generous
        rad=wmax*tmax+tolpar
        tree=cKDTree(thm[idx])
        pr=tree.query_pairs(rad,output_type='ndarray')
        if len(pr)==0: continue
        i=idx[pr[:,0]];j=idx[pr[:,1]]
        D=tm[j]-tm[i]
        sw=D<0; i[sw],j[sw]=j[sw],i[sw]; D=np.abs(D)
        m=(D>tmin)&(D<tmax)
        i,j,D=i[m],j[m],D[m]
        dth=thm[j]-thm[i]; sep=np.linalg.norm(dth,axis=1)
        dE=np.linalg.norm(E0[j]-E0[i],axis=1)
        tp=0.013/r*dE+np.radians(2/3600)
        m=sep<wmax*D+tp
        i,j,D,dth,tp=i[m],j[m],D[m],dth[m],tp[m]
        vp=dth/D[:,None]
        e1=np.linalg.norm(vp-w[i],axis=1); e2=np.linalg.norm(vp-w[j],axis=1)
        tolv=tp/D
        m=(e1<3*sigw[i]+tolv)&(e2<3*sigw[j]+tolv)
        i,j=i[m],j[m]; sc=(e1[m]/(sigw[i]+tolv[m]))**2+(e2[m]/(sigw[j]+tolv[m]))**2
        for a,b,s in zip(i,j,sc):
            key=(a,b)
            if key not in best or s<best[key][0]: best[key]=(s,r)
        if verbose: print(f'r={r:.1f} cand={len(pr)} pass={len(i)} total={len(best)}',flush=True)
    return best
if __name__=='__main__':
    t=pd.read_pickle('data/slow_trk.pkl')
    s=t[(t.rate<6)&(t.rate*t.dt*24>0.5)&(t.elong>50)&((t.mag<23.6)|t.mag.isna())].copy()
    print(len(s))
    rg=np.array([40.,80.])
    b=find_pairs(s,rg)
