"""Signed predictions for the separate earlier-image checks. No frequency search."""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from direct import FREQ,PEAK,T0,read_frames,phot

def fit(r,label,det=False):
    a=r.dropna(subset=['delta']).copy()
    a=a[a.groupby('filt').i.transform('count')>=3]
    ans=dict(sample=label,n=len(a),filters=a.filt.nunique())
    if not len(a):return ans
    f=pd.get_dummies(a.filt,dtype=float).values
    if det:f=np.c_[f,pd.get_dummies(a.det,dtype=float).values]
    w=np.cos(2*np.pi*(FREQ*(a.mjd.to_numpy()-T0)-PEAK))
    y=a.delta.to_numpy()
    cf,_,rank,_=np.linalg.lstsq(f,np.c_[y,w],rcond=None)
    y,w=(np.c_[y,w]-f@cf).T
    df=len(w)-rank-1
    if df<1 or w@w<1e-8:return ans
    b=w@y/(w@w)
    z=y-b*w
    return dict(**ans,signed=b,error=np.sqrt((z@z)/(df*(w@w))),power=w@w)

def report(data):
    out=[]
    for (group,method,mask),g in data.groupby(['group','method','mask']):
        if group=='R':continue
        row=[fit(g,'main'),fit(g,'detector',True)]
        for col in ('det','filt'):
            if g[col].nunique()>1:
                for val in sorted(g[col].unique()):
                    row.append(fit(g[g[col]!=val],'omit_'+val))
        out.extend(dict(group=group,method=method,mask=mask,**x) for x in row)
    return pd.DataFrame(out)

def extract(root):
    root=Path(root)
    meta=pd.read_csv('selection.csv')
    logs=pd.read_csv(root/'log.csv')
    assert set(meta.key)==set(logs.key) and logs.key.is_unique
    print(logs.groupby(['epoch','status']).size(),logs.bytes.sum())
    print(logs.query("status!='ok'").error.astype(str).str.slice(0,100).value_counts().head())
    rows=[]
    for ep in 'OTN':
        if not len(logs[(logs.epoch==ep)&(logs.status=='ok')]):continue
        d=read_frames(root,ep)
        h=meta[meta.epoch==ep].set_index('i').loc[d['i']].reset_index()
        assert len(h)==len(logs[(logs.epoch==ep)&(logs.status=='ok')])
        assert (abs(d['t']-h.t.to_numpy())*86400<5).all()
        assert (logs.set_index('key').loc[h.key].i.values==d['i']).all()
        r=h[['key','epoch','i','det','filters']].rename(columns={'filters':'filt'})
        r=r.assign(mjd=d['mjd'],x=d['x'][:,0],y=d['y'][:,0],group=np.where(h['diff'],ep,'R'))
        for mask,allow in [('main',4100),('clean',0)]:
            sm,ci,sky=phot(d,allow)
            for method,s in [('smooth',sm),('circle',ci)]:
                z=r.assign(method=method,mask=mask,counts=s[:,0],sky=sky[:,0],
                   bright=np.nanmedian(s[:,1:27],axis=1),similar=np.nanmedian(s[:,27:],axis=1),
                   available=np.isfinite(s[:,1:]).sum(axis=1))
                u=np.full_like(s,np.nan)
                for idx in z.groupby(['group','filt']).indices.values():
                    x=s[idx]
                    x=x/np.nanmedian(x,axis=0)-1
                    x[:,np.isfinite(x).sum(axis=0)<3]=np.nan
                    u[idx]=x
                n=np.isfinite(u[:,1:]).sum(axis=1)
                m=np.nanmedian(u[:,1:],axis=1)
                rows.append(z.assign(raw=u[:,0],common=m,nctrl=n,delta=np.where(n>=30,u[:,0]-m,np.nan)))
    return pd.concat(rows,ignore_index=True)

if __name__=='__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        data=extract('earlier_results')
    data.to_csv('remeasured.csv',index=False,float_format='%.16g')
    print(data.query("mask=='main' and method=='smooth'").groupby('group').agg({'mjd':'size','counts':['count','median'],'available':'median','bright':'median','similar':'median','nctrl':'median','x':'min','y':'min'}).to_string())
    stats=report(data)
    stats.to_csv('sensitivity.csv',index=False)
    print(stats.query("sample=='main' or (sample=='detector' and group=='O')").round(6).to_string(index=False))
