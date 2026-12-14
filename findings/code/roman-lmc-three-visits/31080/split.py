"""Simultaneous image photometry at the static central and northern peaks."""
from pathlib import Path
import numpy as np,pandas as pd,sys
from direct import model,solve,read_frames,PEAK,FREQ
from deblend import extract

def fit(t,x,y,flux,northern):
    r,_=solve(t,flux,x,y)
    k=np.isfinite(flux)&np.isfinite(northern)
    p,_=solve(t,flux,x,y,extra=northern[:,None])
    a=np.pi*(FREQ*t-PEAK)
    w=np.column_stack([model(t,x,y),*[f(h*a) for h in (2,4,6) for f in (np.cos,np.sin)],-np.sin(a)])
    beta,_,rank,_=np.linalg.lstsq(w[k],flux[k],rcond=None)
    assert rank==w.shape[1]
    return dict(**r,odd=beta[-1],with_other=p['signed'],with_other_F=p['F'],with_other_phase=p['phase'])
def compute(ep,root,analysis):
    d=read_frames(root,ep)
    align=pd.read_csv(Path(__file__).with_name('alignment.csv')).query('epoch==@ep')
    f=pd.read_csv(analysis/(ep+'_direct.csv'))
    assert np.array_equal(f.i,d['i']) and np.array_equal(align.i,d['i'])
    x=d['x'][:,0];y=d['y'][:,0]
    offset=np.c_[x-np.rint(x),y-np.rint(y)]
    v=d['data'][:,0].astype(float)
    g=((d['dq'][:,0]&np.uint32(0xffffffff ^4100))==0)&np.isfinite(v)&(d['err'][:,0]>0)&np.isfinite(d['err'][:,0])
    data=(v-f.sky.to_numpy()[:,None,None])/(1+f.smooth_common.to_numpy()[:,None,None])
    for width in (.55,.70,.85):
        for shift in (True,False):
            dx=offset+align[['x_corr','y_corr']].values if shift else offset
            for nominal in (True,False):
                center=[0.,0.] if nominal else [-.005,-.02]
                for de,dn in [(0,0),(.02,0),(0,.02),(-.02,0),(0,-.02)]:
                    pos=np.array([center,[.05+de,.15+dn],[.53,.05],[.46,-.18]])
                    xy=10+np.einsum('ijk,mk->imj',d['jac'],pos)+dx[:,None,:]
                    z=extract(data,d['err'][:,0],g,xy,width)
                    fl=z['flux'][:,:2]
                    med=np.nanmedian(fl,axis=0)
                    cap=5*1.4826*np.nanmedian(abs(fl-med),axis=0)
                    for clip in (False,True):
                        s=np.clip(fl-med,-cap,cap) if clip else fl-med
                        for j in (0,1):
                            r=fit(d['t'],x,y,s[:,j],s[:,1-j])
                            yield dict(epoch=ep,part=j,width=width,shift=shift,nominal=nominal,de=de,dn=dn,clip=clip,median=med[j],chi=np.nanmedian(z['chi2']/z['dof']),**r)
def main():
    q=pd.DataFrame([row for ep in 'AB' for row in compute(ep,*map(Path,sys.argv[1:3]))])
    q.to_csv('components.csv',index=False)
    cols=['median','F','phase','signed','odd','with_other','with_other_F','with_other_phase','chi']
    print(q.query('width==.7 and shift and not nominal and not clip and de==0 and dn==0')[['epoch','part']+cols].round(5).to_string(index=False))
    print(q.groupby(['epoch','part'])[['n','signed','odd','with_other','with_other_F']].agg(['min','max']).round(4).to_string())
if __name__=='__main__':main()
