"""Use the specified, constant drift on 533837 in a linearized five-dimensional link scan."""
import numpy as np,csv
from pathlib import Path
f=Path(__file__).resolve().parent
def gradients(v,r):
 row,=[s for s in csv.DictReader(open(f/'gradients.csv')) if s['set']==v and int(s['radius'])==r]
 return int(row['count']), np.array([float(row['dg_da']),float(row['ds_da'])]),None
rows=list(csv.DictReader(open(f/'inputs.csv')))
def col(c):return np.array([float(r[c]) for r in rows])
T=np.arange(101)[:,None]/10
I,J=np.triu_indices(6,k=1)
# Connected iff for every bipartition there is an edge crossing it.
parts=np.array([[(x>>i)&1 for i in range(6)] for x in range(1,32)])
cuts=parts[:,I]!=parts[:,J]
ans=[]
for case,q,p,u,v in [('PDS','','','','tab'),('AstDyS','A_','','A_','syn'),('forward','','','forward_','tab'),('backward','','fit_','fit_','tab')]:
 a,e,s=[col(q+k) for k in ['a','e','sini']]
 m=(a[I]+a[J])/2
 def d(x):return x[...,I]-x[...,J]
 three=1.25*(d(a)/m)**2+2*(d(e)**2+d(s)**2)
 for rad in [250,400,600,900,1500]:
  n,b,_=gradients(v,rad)
  for rate in [0,-.0001,.0001]:
   ang=0
   for j,(phase,freq) in enumerate([('peri','g'),('node','s')]):
    x=col(p+phase)-col(u+freq)*T*1e6/3600
    x[:,2]+=b[j]*rate*.5*T[:,0]**2*1e6/3600
    ang+=((d(x)+180)%360-180)**2
   D=30000*np.sqrt((three+1.e-7*ang)/m)
   L=np.max([np.min(D[:,h],axis=1) for h in cuts],axis=0)
   best=L.argmin()
   ans.append(dict(model=case,radius_m_s=rad,n=n,rate_AU_Myr=rate,link6_m_s=round(L[best],4),T_Myr=best/10,under10=' '.join('%.1f'%(j/10) for j in np.flatnonzero(L<10)) or 'none'))
with open(f/'screen_test.csv','w') as a:
 w=csv.DictWriter(a,fieldnames=ans[0].keys());w.writeheader();w.writerows(ans)
