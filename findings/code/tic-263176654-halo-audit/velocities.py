"""Photometric ephemeris against Gaia RVS. Units BJD TDB, days, km/s, solar mass."""
import csv, numpy as np
from astropy.time import Time
from astropy.timeseries import LombScargle
from scipy.optimize import brentq
P=5.104095
T=2458330.0693
seed=141226
def fit(t,y,s,p=P):
 x=2*np.pi*(t-T)/p
 a=np.column_stack([np.ones(len(t)),np.sin(x),np.cos(x)])
 w=a/s[:,None]
 b=np.linalg.lstsq(w,y/s,rcond=None)[0]
 k=np.hypot(*b[1:])
 r=(y-a@b)/s
 power=1-r@r/np.sum(((y-np.average(y,weights=s**-2))/s)**2)
 ph=(np.arctan2(-b[2],b[1])/(2*np.pi))%1-.5 # falling crossing
 return b,k,ph,power,r@r
def read(f,allvalid=False):
 rows=[r for r in csv.DictReader(open(f)) if r['rv_validity_flag']=='true' and (allvalid or r['outlier_status']=='0') and r['radial_velocity_error']]
 a=np.array([[float(r[c]) for c in ('obs_time_rv','radial_velocity','radial_velocity_error')] for r in rows])
 a=a[np.argsort(a[:,0])].T
 a[0]=Time(a[0]+2455197.5,format='jd',scale='tcb').tdb.jd
 return a
def blind(a):
 t,y,s=a
 f,z=LombScargle(t,y,s).autopower(minimum_frequency=1/40,maximum_frequency=1,samples_per_peak=20)
 return 1/f[z.argmax()],z.max()
def sim(t,y,s,p):
 w=1/s**2
 v=y-np.sum(y*w,axis=-1,keepdims=True)/np.sum(w,axis=-1,keepdims=True)
 x=(t-T)*(2*np.pi)/p
 a,b=np.sin(x),np.cos(x)
 m=lambda a:np.sum(w*a,axis=-1)
 u=lambda a,b:m(a*b)-m(a)*m(b)/m(1)
 aa,ab,bb=u(a,a),u(a,b),u(b,b)
 av,bv=m(a*v),m(b*v)
 return (bb*av**2+aa*bv**2-2*ab*av*bv)/((aa*bb-ab**2)*m(v*v))
def mass(k,p=P,e=0,m1=.664):
 f=1.036149e-7*p*k**3*(1-e*e)**1.5
 return f,brentq(lambda m:m**3/(m+m1)**2-f,0.0001,100)
def main():
 rng=np.random.default_rng(seed)
 for f in ['2400203819405184.csv','2835207319109249920.csv','rv.csv']:
  try:a=read(f)
  except FileNotFoundError:raise
  print(f,a.shape,blind(a),fit(*a))
 a=read('rv.csv')
 t,y,s=a
 b,k,phase,z,chi=fit(*a)
 print('range',t.min(),t.max(),y.min(),y.max(), 'all valid',fit(*read('rv.csv',True)))
 n=int(.6*len(t))
 tr=fit(*a[:,:n]); te=fit(*a[:,n:])
 x=2*np.pi*(t[n:]-T)/P
 pred=tr[0]@np.array([np.ones(len(x)),np.sin(x),np.cos(x)])
 print('split',n,tr,te,'reduction',1-np.sum(((pred-y[n:])/s[n:])**2)/np.sum(((np.average(y[:n],weights=s[:n]**-2)-y[n:])/s[n:])**2))
 keep=np.array([fit(*np.delete(a,i,axis=1))[1:4] for i in range(len(t))])
 print('delete one',keep.min(0),keep.max(0))
 i=np.argsort(rng.random((10000,len(t))),axis=1)
 for r in [sim(t,y[i],s[i],P),sim(t,y,s,np.exp(rng.uniform(0,np.log(40),(10000,1))))]:
  print('null',np.sum(r>=z),np.max(r),len(r))
 print('SB1 masses',mass(33.51732,5.1038036,.05661),mass(33.51732-3*1.46555,5.1038036-.001,.05661+3*.036,.50))
 print('period agreement',(P-5.103803599)/np.hypot(.000311879,.0000058))
 print('fixed circular',mass(k))
 boots=[]
 for j in range(4000):
  ii=rng.integers(len(t),size=len(t))
  aj=a[:,ii]
  boots.append(fit(*aj,p=rng.normal(P,.0000058))[1:3])
 print('bootstrap',np.percentile(boots,[2.5,50,97.5],axis=0))
 with open('phase.csv','w',newline='') as out:
  w=csv.writer(out);w.writerow(['bjd_tdb','phase','rv','sigma','split'])
  for j,(x,yj,sj) in enumerate(a.T):w.writerow([round(x,7),round(((x-T)/P+.25)%1-.25,7),yj,sj,'train' if j<n else 'test'])
if __name__=='__main__':main()
