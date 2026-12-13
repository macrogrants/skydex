from test import *
import pandas as pd
def fitit(r,f,g,phi,add=False):
 t=r.bjd.values-2457000;u=r.flux_err.values;y=r.flux.values
 days=np.floor(t)
 a=t[:,None]*np.array([f,2*f,3*f,4*f,g]+([g-f,f+g] if add else []))*2*np.pi
 X=np.column_stack([np.sin(a),np.cos(a)]);h=a.shape[1]
 w=1/np.maximum(u,np.median(u)/2)
 def solve(m):
  ind=pd.get_dummies(r.group[m],dtype=float).values
  A=np.column_stack([ind,X[m]])
  b=np.linalg.lstsq(A*w[m,None],y[m]*w[m],rcond=None)[0]
  return b[-2*h:-h]+1j*b[-h:],(y[m]-A@b)*w[m]
 m=np.ones(len(t),bool);_,e=solve(m)
 m=abs(e)<6*1.4826*np.median(abs(e))
 b,_=solve(m)
 def project(c):return (c[4]*np.exp(-2j*np.pi*phi)).real
 days0=np.unique(days[m]);jack=np.array([solve(m&(days!=d))[0] for d in days0])
 s=np.std(jack,axis=0)*np.sqrt(len(days0)-1)
 cams=[project(solve(m&(r.camera.values!=k))[0]) for k in r.camera.unique()]
 return dict(n=m.sum(),days=len(days0),cameras=len(cams),primary=abs(b[0]),primary_sn=abs(b[0])/s[0],amp=abs(b[4]),sn=abs(b[4])/s[4],phase=np.angle(b[4])/2/np.pi,offset=(np.angle(b[4])/2/np.pi-phi+.5)%1-.5,proj=project(b),proj_err=np.std([project(x) for x in jack])*np.sqrt(len(days0)-1),dropcam=min(cams) if len(cams)>1 else None,diffsn=abs(b[5])/s[5] if add else 0,sumsn=abs(b[6])/s[6] if add else 0)
out=[]
for name,base in [('czev','czev1667'),('close','j040137')]:
 r=pd.read_csv(root.parent/'ground'/('asassn-'+base+'-sub.csv'),comment='#')
 r=r[(r.quality&0x17==0)&(r.flux_err>0)&np.isfinite(r.flux)&np.isfinite(r.bjd)].drop_duplicates(['camera','image_num']).copy()
 r['group']=r.camera+r.field+r.reference_index.astype(str)
 for band in r.band.unique():
  q=r[r.band==band].groupby('group').filter(lambda x:len(x)>=15)
  if len(q)<80:continue
  for add in [False,True] if name=='czev' else [False]:
   out.append(dict(name=name,band=band,add=add,**fitit(q,*targets[name][1:],add)))
d=pd.DataFrame(out);d.to_csv(root/'diff.csv',index=False);print(d.round(4).to_string(index=False))

