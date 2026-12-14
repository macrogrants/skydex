"""Spatial test. Measure the signed variation over a grid around the saved position."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from direct import read_frames,solve,FREQ,PEAK,CYCLE,X,Y
import sys
GRID=np.arange(-10,11)*.2
offsets=np.stack(np.meshgrid(GRID,GRID),axis=-1).reshape(-1,2)

def maps(d,frame,mask=4100,sigma=.95):
    x,y=d['x'][:,0],d['y'][:,0]
    q=d['dq'][:,0]
    val=d['data'][:,0].astype(float)
    good=((q&np.uint32(0xffffffff ^ mask))==0)&np.isfinite(val)&(d['err'][:,0]>0)&np.isfinite(d['err'][:,0])
    dx=x-np.rint(x)
    dy=y-np.rint(y)
    u=X-dx[:,None,None]
    v=Y-dy[:,None,None]
    r2=u*u+v*v
    sky=np.nanmedian(np.where(good&(r2>=25)&(r2<=81),val,np.nan),axis=(1,2))
    sub=np.where(good,val-sky[:,None,None],0.)
    # Common correction derived from other stars only.
    scale=1+frame.smooth_common.values
    use=np.isfinite(frame.main_smooth)&np.isfinite(scale)&(scale>0)
    use &= ~((~good)&(r2<=2.25)).any(axis=(1,2))
    # Separable Gaussian convolution. No resampling through the center pixel.
    f=lambda delta:np.exp(-.5*((np.arange(-10,11)-delta[:,None,None]-GRID[None,:,None])/sigma)**2)
    a,b=f(dx),f(dy)
    conv=lambda z:((b@z)@a.transpose((0,2,1))).reshape(len(x),-1)
    result=conv(sub)/scale.reshape(-1,1)
    coverage=conv(good.astype(float))/(CYCLE*sigma**2)
    result[(coverage<.975)|~np.array(use)[:,None]]=np.nan
    mid=np.nanmedian(result,axis=0)
    diff=result-mid
    width=np.maximum(1e-4,1.4826*np.nanmedian(np.abs(diff),axis=0))
    return np.where(abs(diff)>5*width,np.nan,diff)

def fitgrid(p):
    z=np.isfinite(p)
    r=offsets[z]
    v=p[z]
    if len(r)<130 or v.max()<=0:raise ValueError('insufficient coverage')
    def err(b):
        dx,dy,s,a,c=b
        return (a*np.exp(-.5*((r[:,0]-dx)**2+(r[:,1]-dy)**2)/s**2)+c)-v
    fit=least_squares(err,[0.,0.,1.15,v.max(),0],
                      bounds=([-2.5,-2.5,.75,0,-np.inf],[2.5,2.5,1.9,np.inf,np.inf]))
    if not fit.success:raise ValueError('location did not converge')
    return fit.x

def design(d,extra=None):
    x,y=d['x'][:,0],d['y'][:,0]
    from direct import model
    m=model(d['t'],x,y)
    if extra is not None:m=np.column_stack([m,extra])
    return np.column_stack([m,np.cos(CYCLE*(FREQ*d['t']-PEAK))])

def field(f,b,minn=60):
    # Joint weighted normal equations per pixel. Invalid measurements carry zero weight.
    k=np.isfinite(f)&np.isfinite(b).all(axis=1)[:,None]
    p=np.full(f.shape[1],np.nan)
    ii=k.sum(axis=0)>=minn
    x=np.nan_to_num(b)
    cross=(x[:,:,None]*x[:,None,:]).reshape(len(b),-1)
    z=(k[:,ii].T@cross).reshape(ii.sum(),b.shape[1],b.shape[1])
    rhs=(np.where(k[:,ii],f[:,ii],0.).T@x)
    if b.shape[1] > 11:
        # The optional pointing check can have empty groups after masking.
        # Fit on observed rows and require the wave to be separately identifiable.
        for j in np.flatnonzero(ii):
            m=k[:,j]
            design=b[m]
            w=design[:,-1]
            xm=design[:,:-1]
            resid=w-xm@np.linalg.lstsq(xm,w,rcond=None)[0]
            if resid@resid>1e-10*len(w):
                p[j]=np.linalg.lstsq(design,f[m,j],rcond=None)[0][-1]
    else:
        p[ii]=np.linalg.solve(z,rhs[:,:,None])[:,-1,0]
    return p

def location(d,f,ep,folder,variant,extra=None,nboot=0):
    b=design(d,extra)
    signed=field(f,b)
    fit=fitgrid(signed)
    j=np.median(d['jac'],axis=0)
    peak=offsets[np.nanargmax(signed)]
    sky=np.linalg.solve(j,fit[:2])
    r=dict(epoch=ep,variant=variant,dx=fit[0],dy=fit[1],distance=np.linalg.norm(fit[:2]),sigma=fit[2],height=fit[3],floor=fit[4],east=sky[0],north=sky[1],px=peak[0],py=peak[1],n=int(np.isfinite(f[:,220]).sum()))
    pd.DataFrame(dict(dx=offsets[:,0],dy=offsets[:,1],value=signed,n=np.isfinite(f).sum(axis=0))).to_csv(folder/(ep+'_'+variant+'_map.csv'),index=False)
    if nboot:
        # Resample groups of 12 scheduled images, preserving all samples in each group.
        rng=np.random.default_rng(2026121402)
        groups=d['i']//12
        units=np.unique(groups)
        draws=[]
        by=[np.where(groups==g)[0] for g in units]
        for k in range(nboot):
            ind=np.concatenate([by[g] for g in rng.integers(len(units),size=len(units))])
            try:
                v=fitgrid(field(f[ind],b[ind]))
                draws.append([k,*v,*np.linalg.solve(j,v[:2])])
            except (ValueError,np.linalg.LinAlgError):continue
        dr=pd.DataFrame(draws,columns='draw dx dy sigma height floor east north'.split())
        dr.to_csv(folder/(ep+'_place_draws.csv'),index=False)
        r.update(draws=len(dr),p50=np.hypot(dr.dx,dr.dy).median(),p95=np.hypot(dr.dx,dr.dy).quantile(.95),p95delta=np.hypot(dr.dx-fit[0],dr.dy-fit[1]).quantile(.95))
    return r

def run(root,folder):
    rows=[]
    for ep in 'AB':
        d=read_frames(root,ep)
        h=pd.read_csv(folder/(ep+'_direct.csv'))
        assert np.array_equal(h.i,d['i'])
        f=maps(d,h)
        rows.append(location(d,f,ep,folder,'base',nboot=600))
        np.savez_compressed(folder/(ep+'_map_inputs.npz'),t=d['t'],flux=f,x=d['x'][:,0],y=d['y'][:,0],offsets=offsets)
        for tag,w in [('fine',.72),('wide',1.14)]:
            v=maps(d,h,sigma=w)
            rows.append(location(d,v,ep,folder,tag))
        extra=pd.get_dummies(d['i']%12,dtype=float,drop_first=True).values
        rows.append(location(d,f,ep,folder,'position',extra=extra))
        print(rows[-4],flush=True)
    stats=pd.DataFrame(rows)
    stats.to_csv(folder/'location.csv',index=False)
    print(stats.round(4).to_string(index=False))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
