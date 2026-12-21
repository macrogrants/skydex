import numpy as np,json
from scipy.stats import chi2
from rv_injection_1000 import setup,testbasis,PER
res=json.load(open('checks-1000/rv-injection-results.json'));rng=np.random.default_rng(42011000);N=6000
for name,keys,scale in [('HIRES',['HIRES'],1),('ALL',['HIRES','SPIROU','NEID','PFS'],1),('ALL_DOUBLE',['HIRES','SPIROU','NEID','PFS'],2)]:
 t,y,l,night,W,A=setup(keys,scale);yw=W@y;out={};Q0=np.linalg.qr(W@A,mode='reduced')[0];L=W@((t-t.mean())/365.25);L-=Q0@(Q0.T@L);lunit=L/np.linalg.norm(L);rr=yw-Q0@(Q0.T@yw);r0=np.linalg.solve(W,rr);wild=(rng.choice([-1,1],(N,len(np.unique(night))))[:,night]*r0[None,:])@W.T;thr=float(max(chi2.ppf(.99,1),np.quantile((wild@lunit)**2,.99,method='higher')));stat=(rr@lunit)**2;out['linear']={'threshold':thr,'delta_chi':float(stat),'param_p':float(chi2.sf(stat,1)),'wild_p':(1+int(sum((wild@lunit)**2>=stat)))/(N+1),'slope_se':float(1/np.linalg.norm(L))};print(name,'linear',out['linear'],flush=True)
 for trend in [False,True]:
  F=np.c_[A,(t-t.mean())/365.25] if trend else A;Q0=np.linalg.qr(W@F,mode='reduced')[0];Q=np.stack([testbasis(t,W,len(Q0.T),Q0,p)[0] for p in PER]);E=Q.transpose(1,0,2).reshape(len(t),-1);tag='curvature' if trend else 'any';R=res['settings'][name][tag];thr=max(R['param_threshold'],R['wild_threshold']);Z=rng.standard_normal((N,len(t)));ZE=Z@E;ph=rng.uniform(0,2*np.pi,N);ci=rng.uniform(0,1,N);sin=np.sqrt(1-ci*ci);out[tag]=[]
  for a,m in [(1,3),(3,6.92),(4.1,13),(5,19.21),(10,80),(5,13)]:
   ms=m*.000954588;P=np.sqrt(a**3/(.61+ms));K=2*np.pi/P*a*ms/(.61+ms)*4740.4704635;v=2*np.pi*(t-t.mean())/(P*365.25);B=W@np.c_[np.cos(v),np.sin(v)];sig=K*np.stack([np.cos(ph),np.sin(ph)],axis=1)@B.T;se=sig@E;qe=ZE+se;qi=ZE+se*sin[:,None];edge=float(np.mean(np.sum(qe.reshape(N,len(PER),2)**2,axis=2).max(axis=1)>thr));iso=float(np.mean(np.sum(qi.reshape(N,len(PER),2)**2,axis=2).max(axis=1)>thr));cell=dict(a=a,m=m,global_edge=edge,global_iso=iso)
   if not trend:
    z=Z@lunit;ss=sig@lunit;cell['trend_edge']=float(np.mean((z+ss)**2>out['linear']['threshold']));cell['trend_iso']=float(np.mean((z+ss*sin)**2>out['linear']['threshold']))
   out[tag].append(cell);print(name,tag,cell,flush=True)
 res['settings'][name]['global_recovery']=out
json.dump(res,open('checks-1000/rv-global-results.json','w'),indent=2)
