"""Descriptive split by availability in the independent Roman source catalog."""
import numpy as np,pandas as pd
from direct import solve,FREQ,PEAK
rows=[]
for ep in 'AB':
 d=pd.read_csv('analysis/'+ep+'_direct.csv')
 t,x,y=d.t.to_numpy(),d.x.to_numpy(),d.y.to_numpy()
 e=pd.read_csv('light.csv').query("epoch==@ep").set_index("i").reindex(d.i)
 avail=e.flux.notna().to_numpy()
 assert np.allclose(t[avail],e.t.to_numpy()[avail],rtol=0,atol=.002/86400)
 high=np.cos(2*np.pi*(FREQ*t-PEAK))>=0
 for method in ['smooth','circle']:
  z=d['main_'+method].to_numpy()
  for name,k in [('all',np.ones(len(t),bool)),('listed',avail),('absent',~avail)]:
   r,_=solve(t,np.where(k,z,np.nan),x,y)
   if r['n']>0:
    r.update(samples=int(k.sum()),bright_n=int((k&high).sum()),faint_n=int((k&~high).sum()),bright_mean=np.nanmean(z[high&k]) if np.isfinite(z[high&k]).any() else np.nan,faint_mean=np.nanmean(z[~high&k]) if np.isfinite(z[~high&k]).any() else np.nan)
    rows.append(dict(epoch=ep,method=method,subset=name,**r))
a=pd.DataFrame(rows)
a.to_csv('analysis/bias.csv',index=False)
print(a.round(5).to_string(index=False))
