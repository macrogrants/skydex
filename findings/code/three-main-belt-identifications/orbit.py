import sys
sys.path.insert(0,'lib')
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False
from astropy.coordinates import EarthLocation
import astropy.units as un
import numpy as np, json,datetime,csv
from pathlib import Path
epoch=2461200.5
mu=.01720209895**2
au=149597870.7
K=SPK.open('de440s.bsp')
def pos(i,t):return K[0,i].compute(t).T/au
mass=np.array([1,1/6023600,1/408523.7,1/328900.56,1/3098708,1/1047.3486,1/3497.898,1/22902.98,1/19412.24])
def planet(t):return np.stack([pos(i,t) for i in [10,1,2,3,4,5,6,7,8]],axis=1)
tt=np.arange(2442000.,2461800.,3.)
spl=CubicSpline(tt,planet(tt))
sv=np.r_[pos(10,epoch),K[0,10].compute_and_differentiate(epoch)[1]/au]
def init(el):
 a,e,i,O,w,M=el[:6]; E=np.radians(M)
 for _ in range(8):E=np.radians(M)+e*np.sin(E)
 r=Rotation.from_euler('XZX',[0,0,0]).as_matrix()
 R=Rotation.from_euler('X',23.439291111,degrees=True).as_matrix()@Rotation.from_euler('ZXZ',[O,i,w],degrees=True).as_matrix()
 return sv+np.r_[R@np.array([np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),0])*a,R@np.array([-np.sin(E),np.sqrt(1-e*e)*np.cos(E),0])*np.sqrt(mu/a)/(1-e*np.cos(E))]
def deriv(t,x):
 y=x.reshape(-1,6);dr=spl(t)[None,:,:]-y[:,None,:3];f=mu*mass/np.sum(dr*dr,axis=2)**1.5
 return np.concatenate([y[:,3:],np.einsum('ij,ijk->ik',f,dr)],axis=1).ravel()
def pred(X,t,obs):
 out=np.zeros((len(t),len(X),3))
 for past in [True,False]:
  ix=t<epoch if past else t>=epoch
  if not ix.any():continue
  z=solve_ivp(deriv,(epoch,min(t)-1 if past else max(t)+1),X.ravel(),rtol=2e-12,atol=2e-14,method='DOP853',dense_output=True)
  assert z.success
  te=t[ix]
  for _ in range(3):
   v=z.sol(te).T.reshape(-1,len(X),6)[:,:,:3]-obs[ix,None,:]
   te=t[ix]-np.linalg.norm(v[:,0],axis=1)/173.1446326847
  out[ix]=v/np.linalg.norm(v,axis=2)[:,:,None]
 return out
sts={l[:3]:l for l in open('stations.html',encoding='latin1') if len(l)>32}
def records(n):
 return [l for l in json.load(open('obs'+n))[0]['OBS80'].splitlines() if len(l)>=80 and l[14] in 'CB ']
def prepare(rows):
 dates=[];xyz=[];radec=[]
 for l in rows:
  y,m,d=l[15:32].split();dates.append(datetime.datetime(int(y),int(m),1)+datetime.timedelta(days=float(d)-1))
  s=sts[l[77:80]];lon=np.radians(float(s[4:13]));c=float(s[13:21]);z=float(s[21:30]);xyz.append(np.array([c*np.cos(lon),c*np.sin(lon),z])*6378.137)
  h,m,s=map(float,l[32:44].split());d,p,q=map(float,l[45:56].split());radec.append([(h+m/60+s/3600)*15,(d+p/60+q/3600)*(-1 if l[44]=='-' else 1)])
 u=Time(dates,scale='utc');t=u.tdb.jd
 obs=pos(3,t)+K[3,399].compute(t).T/au+EarthLocation.from_geocentric(*np.array(xyz).T,unit=un.km).get_gcrs_posvel(u)[0].xyz.to_value(un.au).T
 a,b=np.radians(radec).T
 east=np.stack((-np.sin(a),np.cos(a),a*0),axis=1)
 north=np.stack((-np.cos(a)*np.sin(b),-np.sin(a)*np.sin(b),np.cos(b)),axis=1)
 return t,obs,np.stack((east,north),axis=1)*206264.806
def fit(name,rows,train,X):
 t,obs,projection=prepare(rows);h=np.array([1e-7]*3+[1e-9]*3)
 for step in range(4):
  starts=np.vstack((X,X+np.diag(h),X-np.diag(h)))
  f=np.einsum('ijk,ilk->ilj',projection,pred(starts,t,obs))
  r=f[:,0,:];B=(f[:,1:7]-f[:,7:]).transpose(0,2,1)/2
  A=B[train].reshape(-1,6);dx=np.linalg.lstsq(A,-r[train].ravel(),rcond=None)[0]*h
  if step<3:X=X+dx
  print(name,step,np.round([np.mean(np.sum(r[ix]**2,axis=1))**.5 for ix in [train,~train] if ix.any()],4),flush=True)
 cov=np.linalg.inv(A.T@A)*h[None,:]*h[:,None]*max(.25,np.std(r[train]))**2
 np.savez(name+'.npz',state=X,cov=cov)
 with open(name+'.csv','w',newline='') as g:
  wr=csv.writer(g);wr.writerow(['MPC','used','east_as','north_as','radial_as'])
  for l,b,(e,n) in zip(rows,train,r):wr.writerow([l,int(b),e,n,np.hypot(e,n)])
if __name__=='__main__':
 d=np.load('belt.npy',mmap_mode='r')
 r=records('2026RA137')
 fit('wf',r,np.array([x[77:80]=='F51' for x in r]),init(d[1294629]))
 fit('ra',r,np.ones(len(r),bool),init(d[1294629]))
 r=records('2016GN44')+records('2026TR176')
 fit('dup',r,np.array([x[5:12]=='K16G44N' for x in r]),init(d[1065930]))
 fit('joint',r,np.ones(len(r),bool),init(d[1065930]))
