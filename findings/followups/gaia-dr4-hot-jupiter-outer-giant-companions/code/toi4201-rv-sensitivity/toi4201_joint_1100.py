"""Independent replay of actual Gaia AL+RV local profiles; separate-model controls and forecasts."""
import numpy as np,pandas as pd,json
from scipy.optimize import brentq,least_squares
from astrom_0730 import extract,design,jd_tdb,REF,lfit
from rv_injection_1000 import setup as rv_setup
from pathlib import Path
rng=np.random.default_rng(42011100)
old=json.load(open('checks-1030/toi4201-joint-results.json'))
MS=.61;PAR=5.2700751266821;AUYR=4740.4704635

def anomaly(t,P,e,M0):
 M=(M0+2*np.pi*np.asarray(t)/P+np.pi)%(2*np.pi)-np.pi
 return np.array([brentq(lambda E:E-e*np.sin(E)-v,-np.pi,np.pi,xtol=1e-13) for v in np.ravel(M)]).reshape(M.shape)

def xyz(t,a,m,z):
 e,M0,ci,w,Om=z;mass=m*.000954588;P=np.sqrt(a**3/(MS+mass));E=anomaly(t,P,e,M0);r=a*mass/(MS+mass);u=r*(np.cos(E)-e);v=r*np.sqrt(1-e*e)*np.sin(E);p=u*np.cos(w)-v*np.sin(w);s=u*np.sin(w)+v*np.cos(w);return np.array([p*np.sin(Om)+s*np.cos(Om)*ci,p*np.cos(Om)-s*np.sin(Om)*ci,s*np.sqrt(1-ci**2)]),P

def linev(t,a,m,z):
 # 5-point derivative of independently rotated LOS position
 h=1e-4
 return AUYR*(xyz(t-2*h,a,m,z)[0][2]-8*xyz(t-h,a,m,z)[0][2]+8*xyz(t+h,a,m,z)[0][2]-xyz(t+2*h,a,m,z)[0][2])/(12*h)

def fast_E(t,P,e,M0):
 M=(M0+2*np.pi*t/P+np.pi)%(2*np.pi)-np.pi;lo=M-e;hi=M+e
 for _ in range(45):
  E=(lo+hi)/2;v=E-e*np.sin(E)-M;lo=np.where(v<0,E,lo);hi=np.where(v>=0,E,hi)
 return (lo+hi)/2

def direct(X,y):
 b=np.linalg.lstsq(X,y,rcond=None)[0];r=y-X@b;return float(r@r)

def run(rec):
 floor,scale=rec['floor'],rec['scale'];g,raw=extract('checks-1030/TOI4201',floor=floor);assert len(g)==93 and set(raw.source_id)=={'2997312063605005056'}
 A=design(g,1)/g.err.to_numpy()[:,None];ag=g.al.to_numpy()/g.err.to_numpy();t,y,l,night,W,R=rv_setup(['HIRES','SPIROU','NEID','PFS'],scale);rv=W@y;R=W@R;ta=(jd_tdb(g.jd_tcb.to_numpy())-jd_tdb(REF))/365.25;tr=(t+2450000-jd_tdb(REF))/365.25
 Q=np.linalg.qr(A,mode='reduced')[0];rr=ag-Q@(Q.T@ag)
 pol={str(d):direct(design(g,d)/g.err.to_numpy()[:,None],ag) for d in [1,2,3]};rvpol={str(d):direct(np.c_[R,W@np.column_stack([((tr-tr.mean())**j) for j in range(1,d+1)])] if d else R,rv) for d in [0,1,2]}
 # Separate astrometric Kepler ellipse; its linear TI matrix is independent of RV model.
 def al_res(z):
  P=np.exp(z[0]);e,M=z[1:];E=fast_E(ta,P,e,M);x=np.cos(E)-e;u=np.sqrt(1-e*e)*np.sin(E);X=np.c_[g.s*x,g.s*u,g.c*x,g.c*u]/g.err.to_numpy()[:,None]; X-=Q@(Q.T@X);return rr-X@np.linalg.lstsq(X,rr,rcond=None)[0]
 best=None
 for P in [2.,4.,6.,10.,15.,25.,50.,100.]:
  for e in [.15,.65]:
   for M in [-2.,0.,2.]:
    s=least_squares(al_res,[np.log(P),e,M],bounds=([np.log(1),0,-np.pi],[np.log(120),.95,np.pi]),max_nfev=110,ftol=2e-6,xtol=2e-6,gtol=2e-6);v=float(s.fun@s.fun)
    if best is None or v<best['chi']:best=dict(chi=v,P=float(np.exp(s.x[0])),e=float(s.x[1]),M=float(s.x[2]))
 result=dict(floor=floor,scale=scale,al_polynomial=pol,rv_polynomial=rvpol,al_kepler=best,separate_jerk_slope=pol['3']+rvpol['1'],separate_kepler_quadratic=best['chi']+rvpol['2'],fits=[])
 for f in rec['fits']:
  a,m,z=f['a'],f['m'],f['z'];pos,P=xyz(ta,a,m,z);pred=(pos[0]*g.s.to_numpy()+pos[1]*g.c.to_numpy())*PAR/g.err.to_numpy();v=linev(tr,a,m,z);ca=direct(A,ag-pred);cr=direct(R,rv-W@v);assert abs(ca-f['chi_al'])<2e-6 and abs(cr-f['chi_rv'])<2e-6,(f,ca,cr)
  dates=np.array([2027.,2028.,2029.,2030.]);tf=dates-2017.5;d=.001;slope=(linev(tf+d,a,m,z)-linev(tf-d,a,m,z))/(2*d);vv=linev(tf,a,m,z);dr=dict(a=a,m=m,P=P,chi=ca+cr,chi_al=ca,chi_rv=cr,e=z[0],inclination=float(np.degrees(np.arccos(z[2]))),slope_2027_2030=slope.tolist(),relative_rv_to_2027=(vv-vv[0]).tolist());result['fits'].append(dr)
 print('separate',floor,pol,rvpol,best,result['separate_jerk_slope'],result['separate_kepler_quadratic'],flush=True)
 for r in result['fits']:print(r,flush=True)
 return result
if __name__=='__main__':
 out=[run(x) for x in old]; json.dump(out,open('checks-1100/toi4201-independent.json','w'),indent=2);print('PASS independent brentq, rotation, 5-point velocity and direct least squares, all 16 profiles',flush=True)
