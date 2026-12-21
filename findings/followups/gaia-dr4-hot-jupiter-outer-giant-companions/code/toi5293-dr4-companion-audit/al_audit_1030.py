import numpy as np,pandas as pd,json
from scipy.stats import ncx2,chi2
from astrom_0730 import extract,design,lfit,jd_tdb,REF
from pathlib import Path
rng=np.random.default_rng(52931030);freq=np.arange(.05,25.0001,1/(6*5.5));freq=np.r_[freq,25.];period=1/freq;N=3000
src=pd.read_csv('checks-1030/source.csv',dtype={'source_id':str}).set_index('source_id');ida='2640121486388076032';idb='2640121482094497024';idr='1842656663520849024';raA,decA=src.loc[ida,['ra','dec']].astype(float);raB,decB=src.loc[idb,['ra','dec']].astype(float);dra=(raB-raA)*np.cos(np.deg2rad(decA))*3600;ddec=(decB-decA)*3600
print('wide geometry',dra,ddec,np.hypot(dra,ddec),'arcsec',flush=True)
def fetch(name,floor,strict=True,mask=False):
 path=name if name=='HD217107' else 'checks-1030/'+name;d,raw=extract(path,floor=floor,strict=strict);proj=d.s*dra+d.c*ddec
 if mask and name.startswith('TOI5293'):d=d[np.abs(proj)>1.5].copy()
 return d,raw

def fit_scan(d,nuisance=False,do_null=True):
 t=d.t.to_numpy();y=d.al.to_numpy();e=d.err.to_numpy();A=design(d,1,step=nuisance,harmonics=nuisance)/e[:,None];Q=np.linalg.qr(A,mode='reduced')[0];yy=y/e;rr=yy-Q@(Q.T@yy);S=d.s.to_numpy();C=d.c.to_numpy();E=[];sv=[]
 for P in period:
  ph=2*np.pi*(jd_tdb(d.jd_tcb.to_numpy())-REF)/(365.25*P);B=np.c_[S*np.cos(ph),S*np.sin(ph),C*np.cos(ph),C*np.sin(ph)]/e[:,None];B-=Q@(Q.T@B);u,s,v=np.linalg.svd(B,full_matrices=False);assert s[-1]>s[0]*1e-10;E.append(u);sv.append(s.tolist())
 E=np.stack(E);mat=E.transpose(1,0,2).reshape(len(d),-1);Dchi=np.sum((rr@mat).reshape(len(period),4)**2,axis=1);ii=int(np.argmax(Dchi));out=dict(n=len(d),fov_counts={str(k):int(v) for k,v in d.fov.value_counts().items()},null_chi=float(rr@rr),dof=int(len(d)-Q.shape[1]),best_period=float(period[ii]),peak=float(Dchi[ii]),top=[])
 # separated local maxima, not adjacent grid points of the same peak
 loc=[i for i in range(len(period)) if (i==0 or Dchi[i]>=Dchi[i-1]) and (i==len(period)-1 or Dchi[i]>=Dchi[i+1])];out['top']=[(float(period[i]),float(Dchi[i])) for i in sorted(loc,key=lambda i:Dchi[i],reverse=True)[:10]]
 if do_null:
  order=np.argsort(d.jd_tcb.to_numpy());g=np.empty(len(order),int);g[order]=np.cumsum(np.r_[True,np.diff(d.jd_tcb.to_numpy()[order])>2])-1
  Z=rng.standard_normal((N,len(d)));W=rng.choice([-1,1],(N,g.max()+1))[:,g]*rr[None,:]
  def maxima(x):return np.sum((x@mat).reshape(len(x),len(period),4)**2,axis=2).max(axis=1)
  mg=maxima(Z);mw=maxima(W);a=float(np.quantile(mg,.99,method='higher'));b=float(np.quantile(mw,.99,method='higher'));out.update(blocks=int(g.max()+1),threshold_gaussian=a,threshold_wild=b,threshold=max(a,b),p_gaussian=(1+int(sum(mg>=Dchi[ii])))/(N+1),p_wild=(1+int(sum(mw>=Dchi[ii])))/(N+1))
 return out,Q,rr,mat,Dchi

def audit(name):
 d,raw=fetch(name,.05);print('TARGET',name,'raw',len(raw),'multipeak',int(raw.multipeak.sum()),'blended',int(raw.blended.sum()),'strict usable',len(d),flush=True);out={}
 for floor,strict,mask,nuisance in [(.025,True,False,False),(.05,True,False,False),(.1,True,False,False),(.05,True,False,True),(.05,False,False,False),(.05,True,True,False)]:
  if mask and not name.startswith('TOI5293'):continue
  d,_=fetch(name,floor,strict,mask);tag=f'{floor}_{strict}_{mask}_{nuisance}';r,*_=fit_scan(d,nuisance);R=[]
  for deg in [1,2,3]:
   b,v,c,rr,rank=lfit(design(d,deg,step=nuisance,harmonics=nuisance),d.al.to_numpy(),d.err.to_numpy());R.append(dict(deg=deg,chi=c,rank=rank,coef=b.tolist(),se=np.sqrt(np.diag(v)).tolist()))
  r['polynomial']=R;out[tag]=r;print(name,tag,'n',len(d),'null',round(r['null_chi'],2),'acc delta',round(R[0]['chi']-R[1]['chi'],2),'peak',round(r['peak'],2),'P',round(r['best_period'],3),'p',round(r['p_gaussian'],4),round(r['p_wild'],4),'threshold',round(r['threshold'],2),flush=True)
 d,_=fetch(name,.05)
 for f in [1,2]:
  m=d[d.fov==f];r,*_=fit_scan(m,do_null=False);out[f'fov{f}']=r;print(name,'fov',f,len(m),'peak',r['peak'],'P',r['best_period'],flush=True)
 return out

def sensitivity(d,Q,rr,arr,threshold,par,mstar):
 t=jd_tdb(d.jd_tcb.to_numpy())-REF;S=d.s.to_numpy();C=d.c.to_numpy();e=d.err.to_numpy();Ninj=12000;theta=rng.uniform(0,2*np.pi,Ninj);Om=rng.uniform(0,2*np.pi,Ninj);ci=rng.uniform(-1,1,Ninj);Z=rng.standard_normal((Ninj,len(d)));ZP=Z@arr;cases=[];sel={(.5,10),(1,10),(2,10),(1,20),(2,20),(5,13),(.3,30),(.1,80)}
 for a in [.1,.2,.3,.5,1,2,3,5]:
  for m in [1,3,5,10,13,20,30,80,100]:
   mj=m*.000954588;P=np.sqrt(a**3/(mstar+mj));alpha=par*a*mj/(mstar+mj)
   if P<period.min() or P>period.max():continue
   ph=2*np.pi*t/(365.25*P);c=np.cos(ph);s=np.sin(ph)
   # position at t: alpha*(cos phase*node + sin phase*perpendicular projected with cos(i)); vectorized 4 coefficient orientation
   coef=alpha*np.column_stack([np.sin(Om)*np.cos(theta)+np.cos(Om)*ci*np.sin(theta),-np.sin(Om)*np.sin(theta)+np.cos(Om)*ci*np.cos(theta),np.cos(Om)*np.cos(theta)-np.sin(Om)*ci*np.sin(theta),-np.cos(Om)*np.sin(theta)-np.sin(Om)*ci*np.cos(theta)])
   B=np.c_[S*c,S*s,C*c,C*s]/e[:,None];B-=Q@(Q.T@B);lam=np.sum((coef@B.T)**2,axis=1);power=float(ncx2.sf(threshold,4,lam).mean());rec=dict(a=a,m=m,period=P,alpha=alpha,true_period_power=power,lambda_quantiles=np.percentile(lam,[5,50,95]).tolist())
   if (a,m) in sel:
    # independent 3000 global simulations (fixed seed, same random vectors for fair comparison), no exact-period recovery claim
    n=3000;out=ZP[:n]+coef[:n]@(B.T@arr);rec['global_any_power']=float(np.mean(np.sum(out.reshape(n,len(period),4)**2,axis=2).max(axis=1)>threshold));print('INJECT',rec,flush=True)
   cases.append(rec)
 return cases
if __name__=='__main__':
 out={}
 for name in ['TOI5293A','TOI5293B','TOI5205','HD217107']:
  out[name]=audit(name)
 for name in ['TOI5293A','TOI5205']:
  vals=[]
  for fl in [.05,.10]:
   d,_=fetch(name,fl);r,Q,rr,mat,_=fit_scan(d);par=float(src.loc[ida if name=='TOI5293A' else idr,'parallax']);ms=.54 if name=='TOI5293A' else .392
   vals.append(dict(floor=fl,threshold=r['threshold'],cases=sensitivity(d,Q,rr,mat,r['threshold'],par,ms)))
  out[name]['sensitivity']=vals
 json.dump(out,open('checks-1030/al-audit-results.json','w'),indent=2,default=lambda x:x.item())
