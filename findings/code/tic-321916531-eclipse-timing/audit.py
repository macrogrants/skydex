"""Run inside the extracted directory, with NumPy and pandas. No network."""
import pandas as pd,numpy as np
from pathlib import Path
b=Path(__file__).resolve().parent
P=1.9017693969745546;E=2459501.194311181
def dx(t,k):return (t-E-k*P+P/2)%P-P/2
z=pd.read_csv(b/'ztf.csv')
for tag,u in z.groupby('filtercode'):
 clear=(abs(dx(u.bjd,0))>.10)&(abs(dx(u.bjd,.5))>.10)
 m=u.mag-u.yr.map(u[clear].groupby('yr').mag.median())
 for k in [0,.5,.25,.75]:
  sel=abs(dx(u.bjd,k))<.04
  loss=m[sel].groupby(np.rint((u.bjd[sel]-E)*2/P)).mean()
  if k in [0,.5]:assert (u[sel].catflags==0).all()
  print(tag,k,len(loss),sum(loss>0),loss.mean())
rows=[]
for path in sorted(b.glob("sector*.csv")):
 sec=int(path.stem[6:]);u=pd.read_csv(path);t=u.bjd.values;y=u.flux.values
 for k in [0,.5,.25,.75]:
  d=dx(t,k);events=np.rint((t-E-k*P)/P)
  for j in np.unique(events):
   g=events==j;on=g&(abs(d)<.04);l=g&(d>-.2)&(d<-.1);r=g&(d>.1)&(d<.2)
   if min(on.sum(),l.sum(),r.sum())<2:continue
   loss=(y[l].mean()+y[r].mean())/2-y[on].mean()
   rows.append([sec,k,j,loss])
q=pd.DataFrame(rows,columns=['sec','k','event','loss'])

a=q.groupby('k').loss.agg(['size',lambda l:sum(l>0),'median'])
print(a)
assert a.iloc[:,1].tolist()==[157,72,152,77]
s=q.groupby(['sec','k']).loss.median().unstack();d=s[0]-s[.5]
assert len(d)==13 and (d>0).all()
ids=np.random.default_rng(3126).integers(13,size=(20000,13))
print('paired mean and 95 percent interval',d.mean(),np.percentile(d.values[ids].mean(1),[2.5,97.5]))
for k,v in pd.read_csv(b/'fits.csv').groupby('k'):
 print('period from supplied centers',k,P+np.polyfit(v.cycle,v.dt,1)[0])
al=pd.read_csv(b/'alerts.csv')
assert sum((al.isdiffpos<0)&(abs(dx(al.bjd,0))<.04))==17
print('PASS')

import runpy
runpy.run_path(str(b/'color.py'),run_name='__main__')

# The bootstrap uses the signed count-rate difference for every eclipse event.
tab=q.pivot_table(index='sec',columns='k',values='loss',aggfunc='mean')
assert tab.shape==(13,4)
count=np.random.default_rng(103193).multinomial(13,np.full(13,1/13),size=30000)
t=count@tab.values/13
ratio=tab[.5].mean()/tab[0].mean()
assert abs(ratio-.5162)<.0001
print('TESS mean losses by phase',tab.mean().to_dict())
print('TESS secondary/primary, sector bootstrap',ratio,np.percentile(t[:,2]/t[:,0],[2.5,97.5]))

runpy.run_path(str(b/'sensitivity.py'),run_name='__main__')
