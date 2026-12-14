"""Fresh exposures. No reuse of brightness or location fits from Images55 here."""
import pandas as pd,numpy as np
from analyze60 import get,WEST
from direct import phot,X,Y
from scipy.optimize import least_squares
from deblend import extract
from pathlib import Path
import warnings
SCALE=.105
OFF=np.arange(-13,14)*.2
SKY=np.stack(np.meshgrid(OFF,OFF),axis=-1).reshape(-1,2)*SCALE
POINTS=np.array([[0,0],[-.489072469,-.205287694],[.14,.08],WEST])
def regress(y,g,a,mask):
    if y.ndim==1:y=y[:,None]
    p=np.zeros(y.shape[1])
    q=p.copy()
    for k in np.unique(g[mask]):
        flag=(g==k)&mask
        z=y[flag];w=np.cos(a[flag])[:,None]
        valid=np.isfinite(z)
        n=valid.sum(axis=0)
        x=np.where(valid,w,0.)
        x-=x.sum(axis=0)/np.maximum(1,n)
        x=np.where(valid&(n>=3),x,0.)
        p+=np.sum(x*np.nan_to_num(z),axis=0)
        q+=np.sum(x*x,axis=0)
    return np.divide(p,q,out=np.full_like(p,np.nan),where=q>2)
def position(vals):
    ok=np.isfinite(vals)
    v=vals[ok];uv=SKY[ok]/SCALE
    if len(v)<300 or v.max()<=0:return np.full(5,np.nan)
    def cost(b):
        dx,dy,s,h,r=b
        return h*np.exp(-.5*((uv[:,0]-dx)**2+(uv[:,1]-dy)**2)/s**2)+r-v
    res=least_squares(cost,[0.,0.,1.15,v.max(),0.],bounds=([-3,-3,.75,0,-np.inf],[3,3,1.9,np.inf,np.inf]))
    if not res.success:raise RuntimeError('location failed')
    return res.x
def maps(values,mask,center,jac):
    # Separably evaluate a Gaussian at each grid point using a per-frame sky transform.
    w=10+center[:,None,:]+SKY@jac.transpose(0,2,1)
    out=[]
    for xy,z,m in zip(w,values,mask):
        kx,ky=[np.exp(-.5*((np.arange(21)-xy[:,[i]])/.95)**2) for i in [0,1]]
        norm=(ky@m*kx).sum(axis=1)
        v=(ky@np.where(m,z,0.)*kx).sum(axis=1)
        out.append(np.where(norm>=.975*2*np.pi*.95**2,v,np.nan))
    return np.array(out)
def normalize(d,g,allow):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='All-NaN slice encountered')
        s,_,sky=phot(d,allow)
        norm=np.full(len(g),np.nan)
        for k in np.unique(g):
            ii=(g==k)
            if ii.sum()<3:continue
            u=s[ii].copy()
            med=np.nanmedian(u,axis=0)
            med[np.isfinite(u).sum(axis=0)<3]=np.nan
            r=u[:,1:]/med[1:]
            good=(np.isfinite(r).sum(axis=1)>=20)&np.isfinite(u[:,0])
            norm[ii]=np.where(good,med[0]*np.nanmedian(r,axis=1),np.nan)
    data=d['data'][:,0].astype(float)
    err=d['err'][:,0]
    ok=((d['dq'][:,0]&np.uint32(0xffffffff ^allow))==0)&np.isfinite(data)&np.isfinite(err)&(err>0)&np.isfinite(norm[:,None,None])
    return (data-sky[:,0,None,None])/norm[:,None,None],err/norm[:,None,None],ok
def run():
    d,m,g,a,pr=get('A')
    j=d['jac'][pr]
    pos=np.c_[d['x'][pr,0],d['y'][pr,0]]
    center=pos-np.rint(pos)
    bands=m.filters.values[pr]
    rows=[];fits=[]
    for allow in (4100,0):
        v,e,ok=[z[pr] for z in normalize(d,g,allow)]
        arr=maps(v,ok,center,j)
        xy=10+center[:,None,:]+POINTS@j.transpose(0,2,1)
        for width in (.55,.70,.85):
            fit=extract(v,e,ok,xy,width)
            u=regress(fit['flux'],g[pr],a[pr],np.ones(len(j),dtype=bool))
            fits.append(dict(mask=allow,width=width,original=u[0],farther=u[1],eastern=u[2],west=u[3],medchi=np.nanmedian(fit['chi2']/fit['dof'])))
        for tag in ['none']+sorted(np.unique(bands)):
            keep=bands!=tag
            v=regress(arr,g[pr],a[pr],keep)
            if tag=='none':pd.DataFrame(dict(east=SKY[:,0],north=SKY[:,1],value=v)).to_csv('map'+str(allow)+'.csv',index=False)
            h=position(v)
            sky=h[:2]*SCALE
            rows.append(dict(mask=allow,omit=tag,east=sky[0],north=sky[1],width=h[2],height=h[3],to_west=np.linalg.norm(sky-WEST),to_original=np.linalg.norm(sky)))
    loc=pd.DataFrame(rows)
    loc.to_csv('locations.csv',index=False)
    fit=pd.DataFrame(fits)
    fit.to_csv('joint.csv',index=False)
    print(loc.round(5).to_string(index=False))
    print(fit.round(5).to_string(index=False))
if __name__=='__main__':run()
