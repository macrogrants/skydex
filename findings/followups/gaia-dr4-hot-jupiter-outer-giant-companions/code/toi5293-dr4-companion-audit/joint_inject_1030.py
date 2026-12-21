import numpy as np,pandas as pd,json
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares
from al_audit_1030 import fetch,fit_scan,period,src,ida,REF,jd_tdb,design
rng=np.random.default_rng(52931031);N=3000;Ninj=2000;cells=[(.1,80),(.3,30),(.5,10),(.5,20),(1,10),(1,20),(2,10),(2,20)]
D=pd.read_csv('checks-1030/TOI5293A-hpf.csv');assert len(D)==16
T=D.BJD_TDB.to_numpy();Y=D.rv_ms.to_numpy();er=D.err_ms.to_numpy();group=np.cumsum(np.r_[True,np.diff(T)>.2])-1;assert len(set(group))==15
par=float(src.loc[ida,'parallax']);ms=.54

def setup(floor,js):
 gaia,_=fetch('TOI5293A',floor);ar,Q,ra,MA,_=fit_scan(gaia,do_null=False);jg=jd_tdb(gaia.jd_tcb.to_numpy());yg=gaia.al.to_numpy()/gaia.err.to_numpy();ta=(jg-jd_tdb(REF))/365.25;tr=(T-jd_tdb(REF))/365.25
 Cov=np.diag(er**2)
 for b in set(group):
  i=np.where(group==b)[0];Cov[np.ix_(i,i)]+=(27.4*js)**2
 W=np.linalg.inv(np.linalg.cholesky(Cov));ph=2*np.pi*(T-2459448.9148)/2.930289;A=np.c_[np.ones(len(T)),np.cos(ph),np.sin(ph),np.cos(2*ph),np.sin(2*ph)];Qv=np.linalg.qr(W@A,mode='reduced')[0];yv=W@Y;rv=yv-Qv@(Qv.T@yv);V=[]
 for P in period:
  p=2*np.pi*tr/P;B=W@np.c_[np.cos(p),np.sin(p)];B-=Qv@(Qv.T@B);q=np.linalg.svd(B,full_matrices=False)[0];V.append(q)
 MR=np.stack(V).transpose(1,0,2).reshape(len(T),-1);i=np.argsort(gaia.jd_tcb.to_numpy());bg=np.empty(len(i),int);bg[i]=np.cumsum(np.r_[True,np.diff(gaia.jd_tcb.to_numpy()[i])>2])-1
 def sc(z,m,k):return np.sum((z@m).reshape(len(z),len(period),k)**2,axis=2)
 SA=sc(ra[None,:],MA,4)[0];SR=sc(rv[None,:],MR,2)[0];peak=int(np.argmax(SA+SR))
 ZA=rng.standard_normal((N,len(gaia)));ZR=rng.standard_normal((N,len(T)));WA=rng.choice([-1,1],(N,bg.max()+1))[:,bg]*ra;WR=(rng.choice([-1,1],(N,group.max()+1))[:,group]*np.linalg.solve(W,rv))@W.T
 nA=sc(ZA,MA,4);nR=sc(ZR,MR,2);wA=sc(WA,MA,4);wR=sc(WR,MR,2);ng=np.max(nA+nR,axis=1);nw=np.max(wA+wR,axis=1);tg=float(np.quantile(ng,.99,method='higher'));tw=float(np.quantile(nw,.99,method='higher'));threshold=max(tg,tw);ath=max(float(np.quantile(nA.max(axis=1),.99,method='higher')),float(np.quantile(wA.max(axis=1),.99,method='higher')))
 c=dict(floor=floor,jitter_scale=js,ng=len(gaia),nr=len(T),rv_nights=len(set(group)),chi_null=float(ra@ra+rv@rv),chi_rv_null=float(rv@rv),chi_al_null=float(ra@ra),peak=float((SA+SR)[peak]),period=float(period[peak]),p_gauss=(1+int(sum(ng>=(SA+SR)[peak])))/(N+1),p_wild=(1+int(sum(nw>=(SA+SR)[peak])))/(N+1),threshold=threshold,threshold_g=tg,threshold_w=tw,al_threshold=ath,rv_peak=float(SR.max()),rv_period=float(period[np.argmax(SR)]));print('joint null check',c,flush=True)
 x=W@((T-T.mean())/365.25);x-=Qv@(Qv.T@x);c['rv_linear_slope']=float(x@rv/(x@x));c['rv_linear_se']=float(1/np.linalg.norm(x));print('HPF slope',c['rv_linear_slope'],c['rv_linear_se'],flush=True)
 ctx=dict(gaia=gaia,Q=Q,Qv=Qv,ra=ra,rv=rv,MA=MA,MR=MR,W=W,ta=ta,tr=tr,threshold=threshold,ath=ath,c=c)
 return ctx

def kepler(t,P,e,M0):
 M=(M0+2*np.pi*t/P+np.pi)%(2*np.pi)-np.pi;E=M.copy()
 for i in range(35):
  step=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=step
  if np.max(abs(step))<1e-12:break
 return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E

def signals(c,a,m,e,M0,ci,w,Om):
 mj=m*.000954588;P=np.sqrt(a**3/(ms+mj));astar=a*mj/(ms+mj);X,U,E=kepler(c['ta'],P,e,M0);co=np.cos(w);so=np.sin(w);cn=np.cos(Om);sn=np.sin(Om);ra=astar*par*((co*X-so*U)*sn+(so*X+co*U)*cn*ci);dec=astar*par*((co*X-so*U)*cn-(so*X+co*U)*sn*ci);g=c['gaia'];alg=(ra*g.s.to_numpy()+dec*g.c.to_numpy())/g.err.to_numpy();_,_,EV=kepler(c['tr'],P,e,M0);den=1-e*np.cos(EV);n=2*np.pi/P;dr=-n*np.sin(EV)/den;ds=n*np.sqrt(1-e*e)*np.cos(EV)/den;rv=astar*4740.4704635*np.sqrt(1-ci*ci)*(so*dr+co*ds);return alg,rv,P

def inject(c):
 n=Ninj;M=rng.uniform(-np.pi,np.pi,(n,1));ci=rng.uniform(-1,1,(n,1));w=rng.uniform(-np.pi,np.pi,(n,1));Om=rng.uniform(-np.pi,np.pi,(n,1));MA=c['MA'];MR=c['MR'];ZA=rng.standard_normal((n,len(c['gaia'])))@MA;ZR=rng.standard_normal((n,len(T)))@MR;out=[]
 for a,m in cells:
  for e in [0,.6]:
   if a*(1-e)<.068:continue
   ag,rv,P=signals(c,a,m,e,M,ci,w,Om);GA=ZA+ag@MA;GR=ZR+rv@c['W'].T@MR;DA=np.sum(GA.reshape(n,len(period),4)**2,axis=2);DR=np.sum(GR.reshape(n,len(period),2)**2,axis=2);rec=dict(a=a,m=m,e=e,P=P,joint=float(np.mean((DA+DR).max(axis=1)>c['threshold'])),al=float(np.mean(DA.max(axis=1)>c['ath'])));out.append(rec);print(c['c']['floor'],'inject',rec,flush=True)
 return out

def profile(c):
 out=[]
 for a,m in cells:
  maxe=min(.85,1-.068/a);lb=[0,-np.pi,-.9999,-np.pi,-np.pi];ub=[maxe,np.pi,.9999,np.pi,np.pi]
  def fun(z):
   e,M,ci,w,Om=z;aa,rv,P=signals(c,a,m,e,M,ci,w,Om);aa=aa-c['Q']@(c['Q'].T@aa);v=c['W']@rv;v-=c['Qv']@(c['Qv'].T@v);return np.r_[c['ra']-aa,c['rv']-v]
  best=None
  for j in range(16):
   x=[rng.uniform(0,maxe),rng.uniform(-np.pi,np.pi),rng.uniform(-.9,.9),rng.uniform(-np.pi,np.pi),rng.uniform(-np.pi,np.pi)];res=least_squares(fun,x,bounds=(lb,ub),max_nfev=100,ftol=1e-6,xtol=1e-6,gtol=1e-6);val=float(res.fun@res.fun)
   if best is None or val<best['chi']:best=dict(a=a,m=m,chi=val,z=res.x.tolist(),converged=bool(res.success))
  out.append(best);print(c['c']['floor'],'profile',best,flush=True)
 return out
if __name__=='__main__':
 out=[]
 for floor,js in [(.05,1),(.10,2)]:
  c=setup(floor,js);s=c['c'];s['injection']=inject(c);s['profile']=profile(c);out.append(s)
 json.dump(out,open('checks-1030/joint-results.json','w'),indent=2,default=lambda x:x.item())
