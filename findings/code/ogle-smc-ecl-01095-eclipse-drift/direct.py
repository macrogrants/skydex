import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from clockfit import *
from pathlib import Path
import io,gzip
from scipy.optimize import minimize_scalar
rng=np.random.default_rng(291005)
def read(f):
 x=Path('extended/'+f).read_bytes()
 a,y,err=np.loadtxt(io.BytesIO(gzip.decompress(x) if x.startswith(b'\x1f\x8b') else x)).T
 if a.min()>2400000:a-=2450000
 k=(err>0)&(err<.06)&(abs(y-np.median(y))<.7)
 return a[k],y[k]
def period(a,y,n=5):
 def loss(p):
  A=X((a-a.mean())/p,n)
  res=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
  return np.mean(np.minimum(res**2,.08**2))
 g=np.linspace(P-.00045,P+.00045,501);u=g[np.argmin([loss(p) for p in g])]
 return minimize_scalar(loss,bounds=(u-.000005,u+.000005),method='bounded',options={'xatol':1.e-12}).x
def jack(a,y,n=5):
 def sub(k):
  def ls(p):
   A=X((a[k]-a[k].mean())/p,n)
   return np.mean((y[k]-A@np.linalg.lstsq(A,y[k],rcond=None)[0])**2)
  return minimize_scalar(ls,bounds=(p0-.000025,p0+.000025),method='bounded',options={'xatol':1.e-12}).x
 p0=period(a,y,n)
 season=np.floor((a-1800)/365.25)
 v=np.array([sub(season!=j) for j in np.unique(season)])
 return p0,v.std()*np.sqrt(len(v)-1)*86400
if __name__=='__main__':
 fits=[fit(i) for i in (1,2,3)]
 print('model comparison. Residual scatter in mag, phase in cycles')
 out=[]
 for key in ['IIIdia','III','IIV','IIB','IIIv','IVv']:
  a,y=read(key);print(key,len(a),a.min(),a.max(),end=' ')
  row=[]
  for b,c,_ in fits:
   shape=X(ph(a)-np.polyval(np.r_[b,0],(a-7500)/3000))@c[:-1]
   A=np.c_[np.ones(len(y)),shape];r=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
   row.append(np.std(r))
  print('rms',np.round(row,5))
  out.append([key,len(a),*row])
 np.savetxt('extended/forecast.csv',out,fmt='%s',delimiter=',',header='data,n,constant,quadratic,cubic')
 data={'OGLE-II DIA':read('IIIdia'),'OGLE-II PSF':read('III'),'OGLE-III':(t[old],m[old]),'OGLE-IV':(t[~old],m[~old]),'IV early':(t[(~old)&(t<7800)],m[(~old)&(t<7800)]),'IV late':(t[t>=7800],m[t>=7800])}
 table=[]
 for key,(a,y) in data.items():
  p,s=jack(a,y);v=[period(a,y,h) for h in [3,7]]
  print(key,len(a),p,'JK sec',s,'alt',v)
  table.append([key,len(a),np.mean(a),p,s,*v])
 np.savetxt('extended/periods.csv',table,fmt='%s',delimiter=',',header='series,n,HJDminus2450000,days,season_jack_sec,h3,h7')
