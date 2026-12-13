from test import *
import pandas as pd
out=[]
for k in ('czev','close'):
 j=json.loads((root/(k+'.dr4')).read_text());sid,f,g,p=targets[k];assert j['source_id']==sid
 a=pd.DataFrame(j['columns']);a=a[(a.q_g&j['default_hide']==0)&(a.g_n_obs>=5)&np.isfinite(a.g_mag)]
 b=pd.read_csv(root/(k+'.tsv'),comment='#',sep='\t',dtype=str).iloc[2:]
 shared=a.transit_id.isin(b.TransitID.str.strip())
 after=a.obs_time_tcb_g>2191
 print('post cutoff shared',sum(shared&after));after=after & ~shared; assert not (shared&after).any()
 print(k,'shared',shared.sum(),'new',after.sum())
 for label,r in [('later',a[after]),('overlap',a[shared]),('full',a)]:
  t=r.bjd_tdb_g.values-2457000;y=-1000*r.g_mag.values
  if len(t)<18 or len(np.unique(np.floor(t)))<8:print(label,len(t),'insufficient');continue
  for h in [3,2,4]:out.append(dict(star=k,epoch=label,h=h,**calc(t,y,f,g,p,h)))
df=pd.DataFrame(out);print(df.round(4).to_string(index=False));df.to_csv(root/'dr4.csv',index=False)

