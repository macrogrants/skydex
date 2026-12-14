"""Descriptive earlier image test with fixed colors and timing."""
from pathlib import Path
import numpy as np,pandas as pd,warnings
from direct import phot, read_frames,X,Y
from fitold import fit,correct
def quality(d,bg,allow):
 x,y=d['x'][:,1:27],d['y'][:,1:27]
 u=X-(x-np.rint(x))[...,None,None]
 v=Y-(y-np.rint(y))[...,None,None]
 r2=u*u+v*v
 val=d['data'][:,1:27].astype(float)
 err=d['err'][:,1:27]
 good=np.isfinite(val)&np.isfinite(err)&(err>0)&((d['dq'][:,1:27]&np.uint32(0xffffffff ^ allow))==0)
 inner=np.clip(val-bg[:,1:27,None,None],0,None)
 w=np.where(good&(r2<=16),inner,0)
 def sumw(x):return x.sum(axis=(2,3))
 tot=sumw(w)
 dx=sumw(w*u)/tot;dy=sumw(w*v)/tot
 offset=np.hypot(dx,dy)
 rms=np.sqrt(np.maximum(0,sumw(w*r2)/tot-offset**2))
 ok=(tot>0)&np.isfinite(offset+rms)&(~((~good)&(r2<=2.25)).any(axis=(2,3)))
 r=np.nanmedian(np.where(ok,rms,np.nan),axis=1)
 c=np.nanmedian(np.where(ok,offset,np.nan),axis=1)
 n=ok.sum(axis=1)
 return n,c,r,(n>=12)&(c<1)&(r<2.5)
def check():
 log=pd.read_csv('results/log.csv')
 plan=pd.read_csv('selection.csv')
 p=pd.read_csv('power.csv')
 z=[];q=[];samples=[];refs=[]
 for ep in 'ABC':
  d=read_frames('results',ep)
  m=plan[plan.epoch.eq(ep)].sort_values('i').reset_index(drop=True)
  assert np.array_equal(d['i'],m.i)
  assert abs(d['t']-m.t.values).max()*86400<5
  assert (log.set_index('key').loc[m.key].status=='ok').all()
  t=d['t'];chip=m.det.to_numpy(str)
  group=np.r_[0,np.cumsum(np.diff(t)>.1)].astype(int)
  options=p[(p.program==m.proposal_id.iloc[0])&(p.id==m.id.iloc[0])]
  assert options.primary.sum()==1
  for mask,allow in [('main',4100),('clean',0)]:
   smooth,circle,bg=phot(d,allow)
   n,c,r,flag=quality(d,bg,allow)
   q.append(pd.DataFrame(dict(epoch=ep,i=d['i'],chip=chip,mask=mask,n=n,median_dist=c,rms=r,usable=flag)))
   for method,s in [('smooth',smooth),('circle',circle)]:
    for label,gate in [('main',flag),('all',np.ones(len(t),bool))]:
     out=correct(s,chip,gate)
     samples.append(pd.DataFrame(dict(epoch=ep,i=d['i'],mjd=d['mjd'],group=group,chip=chip,mask=mask,method=method,selection=label,raw=s[:,0],corrected=out[:,0],n_ref=np.isfinite(out[:,1:]).sum(axis=1))))
     for h in options.itertuples():
      a=dict(epoch=ep,mask=mask,method=method,selection=label,primary=h.primary,rate=h.rate,peak=h.phase)
      f=fit(t,out[:,0],chip,group,h.rate,h.phase)
      if ep!='A':
       f['alt']=f['se_alt']=np.nan
      if h.primary:
       v=pd.DataFrame([fit(t,out[:,i],chip,group,h.rate,h.phase) for i in range(1,65)])
       refs.append(v.assign(**a,id=d['id'][0,1:]))
       b=v.amp.where(v.n.ge(max(f['n']*.8,6))).dropna()
       f.update(controls=len(b),atleast=(b>=f['amp']).sum() if np.isfinite(f['amp']) else np.nan,mid=b.median(),scatter=b.std())
      z.append({**a,**f})
 res=pd.DataFrame(z)
 res.to_csv('fit57.csv',index=False)
 pd.concat(q).to_csv('quality57.csv',index=False)
 pd.concat(samples).to_csv('light57.csv',index=False)
 pd.concat(refs).to_csv('references57.csv',index=False)
 print(pd.concat(q).groupby(['epoch','mask']).agg({'usable':'sum','rms':'median','median_dist':'median','n':'min'}))
 print(res.query('primary and selection=="main"').round(5).to_string(index=False))
if __name__=='__main__':
 with warnings.catch_warnings(),np.errstate(invalid='ignore',divide='ignore'):
  warnings.simplefilter('ignore',RuntimeWarning)
  check()
