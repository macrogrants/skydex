import numpy as np,pandas as pd,json
from datetime import datetime,timezone
from al_audit_1030 import fetch,src,ida,idb,idr,REF,design
from scipy.stats import chi2
jd=lambda z:datetime.fromisoformat(z).replace(tzinfo=timezone.utc).timestamp()/86400+2440587.5
D2=jd('2016-05-23T11:35:00');D3=jd('2017-05-28T08:44:00');r2=pd.read_csv('checks-1030/gaiadr2.csv',dtype={'source_id':str}).set_index('source_id');r3=pd.read_csv('checks-1030/gaiadr3.csv',dtype={'source_id':str}).set_index('source_id');out={}
def fitop(d,mask):
 A=design(d[mask],1);err=d.err[mask].to_numpy();pin=np.linalg.pinv(A/err[:,None])/err[None,:];op=np.zeros((A.shape[1],len(d)));op[:,np.asarray(mask)]=pin;return op
for name,sid in [('TOI5293A',ida),('TOI5293B',idb),('TOI5205',idr)]:
 result={};print('HOST',name,flush=True)
 cat={k:table.loc[sid,['pmra','pmdec','pmra_error','pmdec_error','parallax','astrometric_excess_noise']].astype(float).tolist() for k,table in [('DR2',r2),('DR3',r3),('DR4',src)]};print('catalog pm/err/plx/excess',cat,flush=True);result['catalog']=cat
 for fl in [.025,.05,.1]:
  d,_=fetch(name,fl);t=d.jd_tcb.to_numpy();y=d.al.to_numpy();e=d.err.to_numpy();masks={'DR2like':t<=D2,'DR3like':t<=D3,'DR4full':np.ones(len(t),bool),'late_afterDR3':t>D3};ops={k:fitop(d,m) for k,m in masks.items()};fit={}
  for k,l in ops.items():
   b=l@y;v=(l*e)@(l*e).T;fit[k]=dict(n=int(sum(masks[k])),pm=b[3:5].tolist(),pm_se=np.sqrt(np.diag(v))[3:5].tolist(),plx=float(b[2]))
  pairs={}
  for a,b in [('DR2like','DR3like'),('DR3like','DR4full'),('DR3like','late_afterDR3'),('DR2like','late_afterDR3')]:
   L=ops[b][3:5]-ops[a][3:5];df=L@y;C=(L*e)@(L*e).T;stat=float(df@np.linalg.solve(C,df));pairs[a+'-'+b]=dict(diff=df.tolist(),cov=C.tolist(),chi=stat,p=float(chi2.sf(stat,2)))
  # pseudo PM from positional difference at catalog reference epochs, same raw epoch subset maps, not independent releases.
  L2=ops['DR2like'][:2]+(-2)*ops['DR2like'][3:5];L3=ops['DR3like'][:2]+(-1.5)*ops['DR3like'][3:5];lp=(L3-L2)/.5;pseudo=lp@y
  for a in ['DR2like','DR3like']:
   L=ops[a][3:5]-lp;df=L@y;C=(L*e)@(L*e).T;stat=float(df@np.linalg.pinv(C)@df);pairs[a+'-pseudo']=dict(diff=df.tolist(),cov=C.tolist(),chi=stat,p=float(chi2.sf(stat,2)))
  print('floor',fl,fit,'diff',pairs,'pseudo',pseudo,flush=True);result[str(fl)]=dict(fit=fit,pairs=pairs,pseudo=pseudo.tolist())
 out[name]=result
json.dump(out,open('checks-1030/history-results.json','w'),indent=2)
