from modes import *
import re
z=pd.read_csv('ds/field12')
for (b,oid),r in z.groupby(['filtercode','oid']):
 t,y=data(r,b)
 if len(t)<35:continue
 a=fit(t,y,10.235967370625051,10.182142407476512)
 print('field',b,oid,len(t),round(np.hypot((r.ra.median()-60.40522)*.523,r.dec.median()-58.47299)*3600,2),round(a[1]*1000,2),round(a[2],1))
for p in sorted(Path('ds').glob('00*.zip.npz')):
 a=np.load(p);B=a['B']
 for i,phi in [(0,.36),(4,.39)]:
  q=(B[i,:49]*np.exp(-2j*np.pi*phi)).real.reshape(7,7)
  y,x=np.indices(q.shape);w=np.where((abs(x-3)<=1)&(abs(y-3)<=1),np.maximum(q,0),0)
  print(p,i,(w*x).sum()/w.sum(),(w*y).sum()/w.sum(),abs(B[i,-1])/np.std(a['jack']) * (len(a['jack'])-1)**(-.5) if i else '')
r=pd.read_csv('ds/jia',comment='#',sep='\t',on_bad_lines='skip',dtype=str)
for k,v in [(60.40522,58.47299),(58.68961,43.99631)]:
 d=3600*np.hypot((pd.to_numeric(r.RAdeg,errors='coerce')-k)*np.cos(np.deg2rad(v)),pd.to_numeric(r.DEdeg,errors='coerce')-v)
 print('Jia',k,d.count(),d.min(),r.ZTF[d.idxmin()])
