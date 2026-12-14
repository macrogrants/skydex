"""Exploratory spatial map of the fixed alternation term in source 31080."""
import numpy as np,pandas as pd
from pathlib import Path
from direct import model,read_frames,FREQ,PEAK
from spatial import maps,offsets,fitgrid,field

def design(t,x,y,full):
 a=np.pi*(FREQ*t-PEAK)
 even=[f(h*a) for h in [2,4,6] for f in [np.cos,np.sin]]
 extra=[np.cos(a),*[f(h*a) for h in [3,5] for f in [np.cos,np.sin]]] if full else []
 return np.column_stack([model(t,x,y),*even,*extra,-np.sin(a)])
def vector(m):
 w=m[:,-1];x=m[:,:-1]
 z=w-x@np.linalg.lstsq(x,w,rcond=None)[0]
 if z@z<1e-8:raise ValueError('degenerate basis')
 return z/(z@z)
def calc(m,f):
 # Equal missing-value patterns can use the same coefficient weights.
 mask=np.isfinite(f)
 u,id=np.unique(mask.T,axis=0,return_inverse=True)
 out=np.full(f.shape[1],np.nan)
 for j,selected in enumerate(u):
  if selected.sum()<60:continue
  try:w=vector(m[selected])
  except ValueError:continue
  out[id==j]=w@f[np.ix_(selected,id==j)]
 return out
def run():
 rows=[]
 for ep in 'AB':
  d=read_frames('results',ep)
  b=pd.read_csv('analysis/'+ep+'_direct.csv')
  assert np.array_equal(d['i'],b.i)
  f=maps(d,b)
  with np.load('analysis/'+ep+'_map_inputs.npz') as z:np.testing.assert_allclose(f,z['flux'],equal_nan=True)
  c=pd.read_csv('analysis/location.csv').query("epoch==@ep and variant=='base'").iloc[0]
  for full in [False,True]:
   m=design(d['t'],d['x'][:,0],d['y'][:,0],full)
   a=calc(m,f)
   np.testing.assert_allclose(a,field(f,m),atol=1.e-7,rtol=1.e-7,equal_nan=True)
   pd.DataFrame(dict(dx=offsets[:,0],dy=offsets[:,1],value=a)).to_csv('analysis/'+ep+'_alternate_'+str(int(full))+'.csv',index=False)
   r=dict(epoch=ep,full=full,rank=np.linalg.matrix_rank(m),condition=np.linalg.cond(m),center=a[220],main=c.height)
   rows.append(r)
   try:q=fitgrid(a)
   except ValueError:continue
   r.update(dx=q[0],dy=q[1],dist=np.hypot(*q[:2]),from_main=np.hypot(q[0]-c.dx,q[1]-c.dy),height=q[3],sigma=q[2],floor=q[4])
   rng=np.random.default_rng(2026121456)
   group=d['i']//12
   groups=np.unique(group)
   draws=[]
   for l in range(400):
    j=np.concatenate([np.flatnonzero(group==k) for k in rng.choice(groups,len(groups))])
    v=calc(m[j],f[j])
    row=dict(i=l,center=v[220])
    draws.append(row)
    try:p=fitgrid(v)
    except (ValueError,np.linalg.LinAlgError):continue
    row.update(dx=p[0],dy=p[1],dist=np.hypot(*p[:2]),height=p[3],sigma=p[2])
   z=pd.DataFrame(draws)
   z.to_csv('analysis/'+ep+'_alt_draws_'+str(int(full))+'.csv',index=False)
   r.update(n=z.center.count(),low=z.center.quantile(.025),high=z.center.quantile(.975))
   if 'dist' in z:r.update(n_fit=z.dist.count(),p95=z.dist.quantile(.95))
 f=pd.DataFrame(rows)
 f.to_csv('analysis/alternate_location.csv',index=False)
 print(f.round(5).to_string(index=False))
if __name__=='__main__':run()
