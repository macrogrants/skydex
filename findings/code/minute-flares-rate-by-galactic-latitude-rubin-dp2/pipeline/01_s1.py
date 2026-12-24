import pyarrow.parquet as pq,numpy as np,pandas as pd,glob,time
from scipy.spatial import cKDTree
t0=time.time(); F=lambda k:sorted(glob.glob(f'filtered/{k}_*'))
ex=[]
for f in F('expo'):
    e=pq.read_table(f).to_pandas(); e['night']=int(f[-16:-8]); ex.append(e)
e=pd.concat(ex,ignore_index=True)
r=np.sqrt(e.x_sum**2+e.y_sum**2+e.z_sum**2); e['X'],e['Y'],e['Z']=e.x_sum/r,e.y_sum/r,e.z_sum/r
e['err']=np.exp(e.lnerr_sum/e.nq_sum.where(e.nq_sum>0)); e['bad']=(e.n_good_sum>40)&(e.n_good_sum/e.n_sum>.5)
e=e.rename(columns={'mjd_min':'mjd','band_first':'band','n_sum':'n','n_good_sum':'ng'})[['key','night','mjd','band','n','ng','X','Y','Z','err','bad']]
e.to_parquet('work/expo.parquet'); bad=np.sort(e.key[e.bad].values)
G=[]
for f in F('good'):
    g=pq.read_table(f).to_pandas(); g['key']=g.visit*1000+g.detector; g=g[~g.key.isin(bad)]; g['night']=int(f[-16:-8])
    G.append(g.drop(columns=['ssObjectId','isDipole','visit','detector']))
g=pd.concat(G,ignore_index=True); g['band']=g.band.astype('category'); print('good',len(g),'visits-det',len(e),'bad',e.bad.sum(),time.time()-t0)
g=g[g.diaObjectId.fillna(0)!=0].sort_values(['diaObjectId','midpointMjdTai'],kind='stable'); g.to_parquet('work/good.parquet')
q=g.groupby(['diaObjectId','night'],sort=False).agg(n=('ra','size'),a=('midpointMjdTai','min'),b=('midpointMjdTai','max'),ra=('ra','median'),dec=('dec','median'),snr=('snr','max'),rel=('reliability','max'),relmin=('reliability','min'),mag=('psfMag','min'),nk=('key','nunique')).reset_index()
nn=q.groupby('diaObjectId').night.transform('size'); q['nights']=nn; q['dt']=(q.b-q.a)*1440
print('objects',q.diaObjectId.nunique()); c=q[(q.nights==1)&(q.n>=2)&(q.dt>.33)].copy(); print('single-night repeats',len(c),time.time()-t0)
# history from obj
ids=np.sort(c.diaObjectId.values.astype('i8')); oth=np.zeros(len(ids),int); osn=np.zeros(len(ids),int); same=np.zeros(len(ids),int); non=np.zeros(len(ids),int)
own=c.set_index('diaObjectId').night.reindex(ids).values
for f in F('obj'):
    N=int(f[-16:-8]); o=pq.read_table(f).to_pandas(); x=o.diaObjectId.values; j=np.minimum(np.searchsorted(ids,x),len(ids)-1); m=ids[j]==x
    j=j[m]; cn,s=o.n.values[m].astype(int),o.maxsnr.values[m].astype(int); w=own[j]==N
    same[j[w]]=cn[w]; oth[j[~w]]+=cn[~w]; non[j[~w]]+=1; osn[j[~w]]=np.maximum(osn[j[~w]],s[~w])
h=pd.DataFrame({'diaObjectId':ids,'same_all':same,'oth_rows':oth,'oth_nights':non,'oth_snr':osn}); c=c.merge(h,on='diaObjectId')
c.to_parquet('work/c1.parquet'); print('nothing else on other nights',(c.oth_rows==0).sum(),time.time()-t0)
