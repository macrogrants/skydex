import numpy as np,pandas as pd,json
from scipy.stats import ncx2
from scipy.linalg import solve_triangular
G=json.load(open('toi4201-hosted-0930.json'))['groups'];J={'HIRES':43.,'SPIROU':45.2,'NEID':67.,'PFS':13.2}
PER=np.geomspace(30/365.25,60,200);rng=np.random.default_rng(421001);N=5000
MASS=[1,3,6.92,10,13,19.21,30,80];SEP=[.3,.5,1,2,3,4.1,5,7,10]
PH=2*np.pi*(np.arange(720)+.5)/720;CI=(np.arange(80)+.5)/80;SINI=np.sqrt(1-CI*CI)

def setup(keys,scale):
 t=[];y=[];e=[];l=[];night=[];bid=-1
 for k in keys:
  last=-1e99
  for a,b,c in G[k]:
   if a-last>.2:bid+=1
   t.append(a);y.append(b);e.append(c);l.append(k);night.append(bid);last=a
 t,y,e,l,night=map(np.array,[t,y,e,l,night]);C=np.diag(e*e)
 for b in np.unique(night):
  ii=np.where(night==b)[0];C[np.ix_(ii,ii)]+=(J[l[ii[0]]]*scale)**2
 W=np.linalg.inv(np.linalg.cholesky(C));p=2*np.pi*(t-9205.25532)/3.5819194;A=np.c_[np.column_stack([l==k for k in keys]),np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p)];return t,y,l,night,W,A

def testbasis(t,W,rank,Q0,p):
 z=2*np.pi*(t-t.mean())/(p*365.25);B=W@np.c_[np.cos(z),np.sin(z)];B-=Q0@(Q0.T@B);q,s,v=np.linalg.svd(B,full_matrices=False);assert len(s)==2 and s[1]>1e-10*s[0];return q,B

def report(keys,scale):
 t,y,lab,night,W,A=setup(keys,scale);res={};print('SET',keys,scale,'n',len(y),'nights',len(np.unique(night)),flush=True)
 for trend in [False,True]:
  F=np.c_[A,(t-t.mean())/365.25] if trend else A;Q0=np.linalg.qr(W@F,mode='reduced')[0];yw=W@y;rr=yw-Q0@(Q0.T@yw);Q=np.stack([testbasis(t,W,len(Q0.T),Q0,p)[0] for p in PER]);E=Q.transpose(1,0,2).reshape(len(t),-1)
  obs=np.sum((rr@E).reshape(-1,2)**2,axis=1);r0=np.linalg.solve(W,rr);wild=(rng.choice([-1,1],(N,len(np.unique(night))))[:,night]*r0[None,:])@W.T
  def maxima(Z):return np.sum((Z@E).reshape(len(Z),len(PER),2)**2,axis=2).max(axis=1)
  z=rng.standard_normal((N,len(t)));mg=maxima(z);mw=maxima(wild);thr_g=float(np.quantile(mg,.99,method='higher'));thr_w=float(np.quantile(mw,.99,method='higher'));thr=max(thr_g,thr_w)
  R=dict(trend=trend,n=len(t),nights=len(np.unique(night)),null_chi=float(rr@rr),peak_period=float(PER[np.argmax(obs)]),peak_chi=float(obs.max()),param_threshold=thr_g,wild_threshold=thr_w,global_p_gaussian=(1+int(sum(mg>=obs.max())))/(N+1),global_p_wild=(1+int(sum(mw>=obs.max())))/(N+1),cells=[])
  print('scan',trend,{k:v for k,v in R.items() if k!='cells'},flush=True)
  for a in SEP:
   for m in MASS:
    mj=m*.000954588;P=np.sqrt(a**3/(.61+mj));K=2*np.pi/P*a*mj/(.61+mj)*4740.4704635
    if P<PER[0] or P>PER[-1]:continue
    q,B=testbasis(t,W,len(Q0.T),Q0,P);coef=np.stack([np.cos(PH),np.sin(PH)]);lam=np.sum((K*(B@coef))**2,axis=0)
    pe=ncx2.sf(thr,2,lam);pi=ncx2.sf(thr,2,lam[:,None]*SINI[None,:]**2)
    R['cells'].append(dict(a=a,m=m,P=float(P),K=float(K),edge=float(pe.mean()),iso=float(pi.mean()),edge_worst=float(pe.min()),edge_best=float(pe.max()),lambda_min=float(lam.min()),lambda_max=float(lam.max())))
  # one MC cross-check at 5 AU,19.21 MJ under fixed Gaussian covariance, independent draws and phases
  a=5.;m=19.21*.000954588;P=np.sqrt(a**3/(.61+m));K=2*np.pi/P*a*m/(.61+m)*4740.4704635;q,B=testbasis(t,W,len(Q0.T),Q0,P);nmc=20000;ph=rng.uniform(0,2*np.pi,nmc);mu=K*np.stack([np.cos(ph),np.sin(ph)],axis=1)@B.T@q;mc=np.mean(np.sum((mu+rng.standard_normal(mu.shape))**2,axis=1)>thr);cell=next(c for c in R['cells'] if c['a']==5 and c['m']==19.21);R['mc_edge5au']=float(mc);print('MC',mc,cell['edge'],flush=True);assert abs(mc-cell['edge'])<.025
  for a,m in [(1,3),(3,6.92),(4.1,13),(5,19.21),(10,80),(5,13)]:
   c=next((c for c in R['cells'] if c['a']==a and c['m']==m),None)
   if c:print('cell',a,m,'P',round(c['P'],2),'edge',round(c['edge'],3),'iso',round(c['iso'],3),'phase min/max',round(c['edge_worst'],3),round(c['edge_best'],3),flush=True)
  res['curvature' if trend else 'any']=R
 return res

def blind():
 d=pd.read_csv('HD217107-NETS-RV-0800.tsv',sep='\t',comment='#',skipinitialspace=True);d=d[d.Star.astype(str).str.strip()=='HD217107'].copy();t=pd.to_numeric(d.JD).to_numpy();y=pd.to_numeric(d.RVel).to_numpy();err=pd.to_numeric(d.e_RVel).to_numpy();l=d.Inst.astype(str).str.strip().to_numpy();jit={'neid':2.74,'minervat1':12.,'minervat2':39.4,'minervat3':20.8,'minervat4':6.22,'hirespre':2.74,'hirespost':4.16,'apf':2.38,'hamilton':13.2,'coralie':.0084,'tull':.03};canon=lambda z:z.lower().replace(' ','').replace('_','').replace('-','');err=np.hypot(err,[jit[canon(z)] for z in l]);p=2*np.pi*(t-2455201.109)/7.126870132;A=np.c_[np.column_stack([l==k for k in sorted(set(l))]),np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p)]/err[:,None];Q=np.linalg.qr(A,mode='reduced')[0];r=y/err-Q@(Q.T@(y/err));results=[]
 for P in PER:
  ph=2*np.pi*(t-t.mean())/(P*365.25);B=np.c_[np.cos(ph),np.sin(ph)]/err[:,None];B-=Q@(Q.T@B);q=np.linalg.qr(B,mode='reduced')[0];results.append(float(np.sum((q.T@r)**2)))
 best=float(PER[np.argmax(results)]);print('blind HD217107',len(t),best,'years delta chi2',max(results),flush=True);return dict(n=len(t),period=best,delta_chi=max(results))
if __name__=='__main__':
 out={'blind':blind(),'settings':{}}
 for keys,scale,name in [(['HIRES'],1,'HIRES'),(list(G),1,'ALL'),(list(G),2,'ALL_DOUBLE')]:out['settings'][name]=report(keys,scale)
 json.dump(out,open('checks-1000/rv-injection-results.json','w'),indent=2)
