import numpy as np,pandas as pd,time,glob,pyarrow.parquet as pq
from scipy.spatial import cKDTree
from astropy.coordinates import SkyCoord
import astropy.units as u
pd.set_option('display.width',250,'display.max_columns',40); t0=time.time()
c=pd.read_parquet('work/c3.parquet'); c=c[c.nb_oth==0].reset_index(drop=True)
c['b']=SkyCoord(c.ra.values*u.deg,c.dec.values*u.deg).galactic.b.deg
X=lambda r,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(r)),np.cos(np.radians(d))*np.sin(np.radians(r)),np.sin(np.radians(d))]
e=pd.read_parquet('work/expo.parquet'); e=e[(e.n>=3)&~e.bad]; e['band']=e.band.astype(str)
R=2*np.sin(np.radians(0.105)/2); as1=np.radians(1/3600); LC=[]
for N,q in c.groupby('night'):
    x=e[e.night==N]; d=pq.read_table(f'filtered/ctx_{N}.parquet').to_pandas(); d['key']=d.visit*1000+d.detector
    P=X(q.ra.values,q.dec.values)
    L=cKDTree(x[['X','Y','Z']].values).query_ball_point(P,R); ii=np.repeat(q.index.values,[len(z) for z in L]); jj=np.concatenate([np.array(z,int) for z in L])
    cov=pd.DataFrame({'i':ii,'key':x.key.values[jj],'mjd':x.mjd.values[jj],'band':x.band.values[jj],'err':x.err.values[jj]})
    L=cKDTree(X(d.ra.values,d.dec.values)).query_ball_point(P,1.0*as1); ii=np.repeat(q.index.values,[len(z) for z in L]); jj=np.concatenate([np.array(z,int) for z in L])
    s=d.iloc[jj]; det=pd.DataFrame({'i':ii,'key':s.key.values,'mjd2':s.midpointMjdTai.values,'band2':s.band.astype(str).values,'flux':s.psfFlux.values,'ferr':s.psfFluxErr.values,'rel':s.reliability.values,'dip':s.isDipole.values,'trail':s.trailLength.values,'sso':s.ssObjectId.fillna(0).values!=0}).sort_values('rel').drop_duplicates(['i','key'],keep='last')
    LC.append(cov.merge(det,on=['i','key'],how='outer'))
l=pd.concat(LC,ignore_index=True); l['mjd']=l.mjd.fillna(l.mjd2); l['band']=l.band.fillna(l.band2); l['err']=l.ferr.fillna(l.err); l['det']=l.flux.notna()
l=l[l.err.notna()].sort_values(['i','mjd']); l['up']=np.where(l.det,l.flux,5*l.err)
def f(z):
    best=(0,0,0,0,0); D=z[z.det&(z.flux>0)]
    for b,y in z.groupby('band'):
        w=y[y.det&(y.flux>0)&(y.rel>.5)]
        if len(w)==0: continue
        p=w.loc[w.flux.idxmax()]; r=p.flux/np.maximum(y.up,1); sg=(p.flux-y.up)/np.hypot(p.err,y.err)
        pre=y.mjd<p.mjd; k=(sg>3)
        cpre=r[pre&k].max() if (pre&k).any() else 1; cpost=r[~pre&k].max() if (~pre&k).any() else 1
        if max(cpre,cpost)>best[0]: best=(max(cpre,cpost),cpre,cpost,len(w),len(y))
    return pd.Series(best+(int((D.rel>.5).sum()),int(z.dip.fillna(False).sum()),int(z.sso.fillna(False).astype(bool).sum())),index=['contrast','cpre','cpost','ndb','ncb','ndet','ndip','nsso'])
h=l.groupby('i')[['mjd','band','flux','err','rel','dip','sso','det','up']].apply(f); c=c.join(h)
l.to_parquet('work/lc.parquet'); c.to_parquet('work/c4.parquet'); print(f'{time.time()-t0:.0f}s')
for k in (1.5,2,3,5): 
    m=c.contrast>k; print('contrast>',k,m.sum(),'|b|>15',(m&(c.b.abs()>15)).sum(),'both sides',(m&(c.cpre>1.3)&(c.cpost>1.3)).sum())
m=(c.contrast>1.5)&(c.nsso==0); print(c[m].night.value_counts().head(12).to_dict())
s=c[m&(c.b.abs()>15)].sort_values('contrast',ascending=False); print(s.head(40)[['ra','dec','b','night','n','ncb','dt','snr','mag','contrast','cpre','cpost','nb','cov_nights','ndip','n20','disp']].round(2).to_string())
