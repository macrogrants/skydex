"""Reconstruct the present radial velocities of Yan et al. (2026), and test
the resulting paths. Units: pc, Myr, km/s, mas/yr, degrees. Run with --help.
"""
from pathlib import Path
import argparse, time
import numpy as np
import pandas as pd
import astropy.units as u
from galpy.orbit import Orbit
from galpy.potential import MWPotential2014, LogarithmicHaloPotential

HERE=Path(__file__).resolve().parent
K=1.022712165
G=4.74047046
RO,VO=8.178,232.
def data():
    a=pd.read_csv(HERE/'inputs.csv',float_precision='round_trip')
    assert len(a)==476 and a.source_id.nunique()==462 and a.host.nunique()==175
    assert a.row.is_unique and (a.label==2).sum()==109
    return a

def basis(ra,dec):
    r,d=np.radians(ra),np.radians(dec)
    c,s=np.cos,np.sin
    return (np.stack([c(r)*c(d),s(r)*c(d),s(d)],-1),
            np.stack([-s(r),c(r),0*r],-1),np.stack([-s(d)*c(r),-s(d)*s(r),c(d)],-1))

def dot(a,b):
    return np.einsum('...i,...i->...',a,b)

def geometry(a):
    n,e,j=basis(a.ra.to_numpy(),a.dec.to_numpy())
    c,p,q=basis(a.cra.to_numpy(),a.cdec.to_numpy())
    r=n*(1000/a.parallax.to_numpy()[:,None])-c*(1000/a.cplx.to_numpy()[:,None])
    v=G*(a.pmra.to_numpy()[:,None]*e+a.pmdec.to_numpy()[:,None]*j)/a.parallax.to_numpy()[:,None]
    v-=G*(a.cpe.to_numpy()[:,None]*p+a.cpn.to_numpy()[:,None]*q)/a.cplx.to_numpy()[:,None]+c*a.crv.to_numpy()[:,None]
    return n,c,r,v

def linear(a):
    a=a.copy()
    n,c,r,v=geometry(a)
    x=r-dot(r,n)[:,None]*n
    y=v-dot(v,n)[:,None]*n
    tau=dot(x,y)/dot(y,y)
    a['tlin']=tau/K
    a['rv']=dot(r,n)/tau-dot(v,n)
    a['dlin']=np.linalg.norm(x-y*tau[:,None],axis=-1)
    a['vlin']=np.linalg.norm(v+n*a.rv.to_numpy()[:,None],axis=-1)
    a['linear']=(a.tlin>0)&(a.tlin<a.age)&(a.dlin<15)&(a.vlin<5)
    return a

def model(key):
    if key=='m17':
        from galpy.potential.McMillan17 import McMillan17, ro, vo
        return McMillan17,ro,vo
    if key=='mw':return MWPotential2014,RO,VO
    if key=='log':return LogarithmicHaloPotential(q=.9,core=.04,normalize=1.),RO,VO
    raise ValueError(key)

def observables(a):
    star=a[['ra','dec','parallax','pmra','pmdec','rv']].to_numpy().copy()
    cl=a[['cra','cdec','cplx','cpe','cpn','crv']].to_numpy().copy()
    for z in [star,cl]:z[:,2]=1/z[:,2]
    return star,cl

def xyz(y):
    r,vr,vt,z,vz,a=np.moveaxis(y,-1,0)
    c,s=np.cos(a),np.sin(a)
    return np.stack([r*c,r*s,z],-1),np.stack([vr*c-vt*s,vr*s+vt*c,vz],-1)

def track(a,key,step,future):
    pot,ro,vo=model(key)
    st,cl=observables(a)
    o=Orbit(np.vstack([cl,st]),radec=True,ro=ro,vo=vo,zo=.0208,solarmotion='schoenrich')
    times=np.arange(int(np.ceil(a.age.max()/step))+1)*step
    o.integrate((1 if future else -1)*times*u.Myr,pot,method='dop853_c',progressbar=False,numcores=1)
    x,v=xyz(o.getOrbit())
    n=len(a)
    x=(x[n:]-x[:n])*ro*1000
    v=(v[n:]-v[:n])*vo
    assert np.isfinite(x).all() and np.isfinite(v).all()
    # A rigid transformation must not change relative speeds.
    if 'vlin' in a: assert np.max(abs(np.linalg.norm(v[:,0],axis=-1)-a.vlin.values))<.0001
    return x,v

def closest(a,x,v,step):
    # On each time segment solve the quadratic inequality ||v + s*dv|| < 5,
    # then minimize separation only over the admissible subinterval.
    r=x[:,:-1];dx=np.diff(x,axis=1); w=v[:,:-1];dv=np.diff(v,axis=1)
    upper=np.clip(a.age.to_numpy()[:,None]/step-np.arange(r.shape[1]),0.,1.)
    best=-dot(r,dx)/np.maximum(dot(dx,dx),1.e-30)
    b=np.clip(best,0,upper)
    sep=np.linalg.norm(r+dx*b[...,None],axis=-1)
    sep[upper==0]=np.inf
    ii=np.arange(len(a)); jj=np.argmin(sep,axis=1)
    speed=np.linalg.norm(w[ii,jj]+dv[ii,jj]*b[ii,jj,None],axis=-1)
    mu=dot(w,dv); amp=np.maximum(dot(dv,dv),1.e-30)
    discr=mu*mu-amp*(dot(w,w)-25)
    d=np.sqrt(np.maximum(0,discr))
    lo=np.maximum(0,(-mu-d)/amp)
    hi=np.minimum(upper,(-mu+d)/amp)
    f=np.clip(best,lo,hi)
    joint=np.linalg.norm(r+dx*f[...,None],axis=-1)
    joint[(discr<=0)|(hi<=lo)]=np.inf
    kk=np.argmin(joint,axis=1)
    return np.column_stack([sep[ii,jj],(jj+b[ii,jj])*step,speed,joint[ii,kk],(kk+f[ii,kk])*step])

def integrate(a,key,step=.5,future=False):
    a=a.sort_values('age',kind='stable')
    chunks=[]
    for i in range(0,len(a),64):
        b=a.iloc[i:i+64]
        x,v=track(b,key,step,future)
        s=closest(b,x,v,step)
        chunks.append(pd.DataFrame(s,index=b.index,columns=['d','t','v','dslow','tslow']))
    z=pd.concat(chunks)
    z.loc[~np.isfinite(z.dslow),'tslow']=np.nan
    z['pass']=(z.dslow<15)
    return z.add_prefix(key+'_')

def nominal(out,models,step=.5,future=False):
    a=linear(data())
    assert a.linear.all()
    for orig,fit in [('dmin','dlin'),('dv','vlin'),('tesc','tlin')]:
        diff=abs(a[orig].abs()-a[fit])
        print(orig,'median/max abs error',np.median(diff),np.max(diff))
    a=a[['row','source_id','host','label','age','tlin','rv','dlin','vlin']].join(a.drop(columns=['row','source_id','host','label','age','tlin','rv','dlin','vlin']))
    columns=list(a.columns[:9])
    for key in models:
        q=integrate(a,key,step,future)
        a=a.join(q)
        columns+=list(q.columns)
        print(key,'distance only, speed at minimum, any joint pass, label 2 joint',sum(q[key+'_d']<15),sum((q[key+'_d']<15)&(q[key+'_v']<5)),sum(q[key+'_pass']),sum(q[key+'_pass']&(a.label==2)),flush=True)
    a[columns].to_csv(out,index=False,float_format='%.10g')

def draw(nd,seed=8114216):
    # Shared draws for repeated source IDs and repeated clusters.
    a=data()
    random=np.random.default_rng(seed)
    s=a.drop_duplicates('source_id')
    c=a.drop_duplicates('host')
    correlations=np.repeat(np.eye(3)[None,:,:],len(s),axis=0)
    for i,j,col in [(0,1,'parallax_pmra_corr'),(0,2,'parallax_pmdec_corr'),(1,2,'pmra_pmdec_corr')]:
        correlations[:,i,j]=correlations[:,j,i]=s[col].values
    L=np.linalg.cholesky(correlations)
    sizes=s[['parallax_error','pmra_error','pmdec_error']].to_numpy()
    a0=a.copy()
    a=pd.concat([a]*nd,ignore_index=True)
    a['draw']=np.repeat(np.arange(nd),len(a0))
    u0=pd.Index(s.source_id).get_indexer(a0.source_id)
    u1=pd.Index(c.host).get_indexer(a0.host)
    ds=np.einsum('sij,dsj->dsi',L,random.normal(size=(nd,len(s),3)))*sizes
    dc=random.normal(size=(nd,len(c),4))*c[['ecplx','ecpe','ecpn','ecrv']].to_numpy()
    a[['parallax','pmra','pmdec']]+=ds[:,u0,:].reshape(-1,3)
    a[['cplx','cpe','cpn','crv']]+=dc[:,u1,:].reshape(-1,4)
    assert ((a.parallax>0)&(a.cplx>0)).all()
    return linear(a)

def monte(out,nd,key):
    a=draw(nd)
    z=a.loc[a.linear]
    print(key,'rows, reselected, time',len(a),len(z),time.time(),flush=True)
    q=integrate(z,key)
    a=a.join(q)
    y=a[['row','draw','linear']].copy()
    y[key+'_joint']=a[key+'_pass'].eq(True)
    y[key+'_dist']=a[key+'_d']<15
    y[key+'_min']=(a[key+'_v']<5)&y[key+'_dist']
    print(y.groupby('draw').sum().iloc[:,1:].describe(),flush=True)
    y.to_csv(out,index=False)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--models',nargs='+',default=['mw','log'],choices=['mw','log','m17'])
    p.add_argument('--step',type=float,default=.5)
    p.add_argument('--future',action='store_true')
    p.add_argument('--draws',type=int,default=0,help='Monte Carlo, one model per run')
    p.add_argument('--out',type=Path,default=Path('run.csv'))
    args=p.parse_args()
    if args.draws:
        assert len(args.models)==1
        monte(args.out,args.draws,args.models[0])
    else:nominal(args.out,args.models,args.step,args.future)
