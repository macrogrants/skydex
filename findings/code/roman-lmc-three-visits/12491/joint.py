import sys,numpy as np,pandas as pd
from pathlib import Path
src=int(sys.argv[1])
root=Path('.')
sys.path.insert(0,str(root))
from direct import *
from deblend import extract
z=pd.read_csv('local'+str(src)+'.csv')
offsets=z[['east','north']].to_numpy()
assert np.linalg.norm(offsets[0])<1e-4
use=offsets[np.linalg.norm(offsets,axis=1)<.70]
loc=pd.read_csv(root/'analysis/location.csv').query("variant=='base'")
print(loc[['epoch','distance','east','north']].round(5).to_string(index=False))
if src==12491:
 use=np.vstack([use,[.14,.08],[-.16665,.005925]])
elif np.linalg.norm(loc[['east','north']].mean())>.105:
 use=np.vstack([use,loc[['east','north']].mean()])
print('fixed sky coordinates relative to lead in arcsec',use)
rows=[];meas=[]
for ep in 'AB':
 d=read_frames(root/'results',ep)
 align=pd.read_csv(root/'analysis'/(ep+'_alignment.csv'))
 f=pd.read_csv(root/'analysis'/(ep+'_direct.csv'))
 assert np.array_equal(f.i,d['i']) and np.array_equal(align.i,d['i'])
 x=d['x'][:,0];y=d['y'][:,0]
 o=np.c_[x-np.rint(x)+align.x_corr.values,y-np.rint(y)+align.y_corr.values]
 v=d['data'][:,0].astype(float)
 g=((d['dq'][:,0]&np.uint32(0xffffffff ^4100))==0)&np.isfinite(v)&(d['err'][:,0]>0)
 data=(v-f.sky.to_numpy()[:,None,None])/(1+f.smooth_common.to_numpy()[:,None,None])
 for width in (.55,.7,.85):
  for shift in (True,False):
   dx=o if shift else np.c_[x-np.rint(x),y-np.rint(y)]
   xy=10+np.einsum('ijk,mk->imj',d['jac'],use)+dx[:,None,:]
   z=extract(data,d['err'][:,0],g,xy,width)
   for i,(east,north) in enumerate(use):
    flux=z['flux'][:,i]
    center=np.nanmedian(flux)
    cap=5*1.4826*np.nanmedian(abs(flux-center))
    r,curve=solve(d['t'],np.clip(flux-center,-cap,cap),x,y)
    a=dict(src=src,ep=ep,width=width,corr=shift,part=i,east=east,north=north,med=center,medse=np.nanmedian(z['se'][:,i]),chi=np.nanmedian(z['chi2']/z['dof']),**r)
    rows.append(a)
    if shift and width==.70:
     meas.append(pd.DataFrame(dict(ep=ep,i=d['i'],part=i,t=d['t'],flux=flux,corrected=curve,se=z['se'][:,i])))
pd.concat(meas).to_csv('measure'+str(src)+'.csv',index=False)
q=pd.DataFrame(rows)
q.to_csv('deblend'+str(src)+'.csv',index=False)
print(q[q['corr']&q.width.eq(.7)][['ep','part','med','medse','chi','F','phase','signed']].round(4).to_string(index=False))
print(q.groupby(['ep','part']).signed.agg(['min','max']).round(4).to_string())
