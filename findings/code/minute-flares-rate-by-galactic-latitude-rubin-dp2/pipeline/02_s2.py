import numpy as np,pandas as pd,time
from scipy.spatial import cKDTree
t0=time.time()
c=pd.read_parquet('work/c1.parquet'); c=c[c.oth_rows==0].reset_index(drop=True)
g=pd.read_parquet('work/good.parquet',columns=['diaObjectId','midpointMjdTai','ra','dec','raErr','decErr','psfFlux','psfFluxErr','band'])
g=g[g.diaObjectId.isin(c.diaObjectId)]; g=g.merge(c[['diaObjectId']].assign(i=c.index),on='diaObjectId').sort_values(['i','midpointMjdTai'],kind='stable')
f=g.groupby('i').first(); l=g.groupby('i').last()
dx=(l.ra-f.ra)*np.cos(np.radians(f.dec))*3600; dy=(l.dec-f.dec)*3600; s=np.sqrt((f.raErr**2+l.raErr**2+f.decErr**2+l.decErr**2)/2)*3600
c['disp']=np.hypot(dx,dy); c['dispsig']=c.disp/np.sqrt(s**2+.03**2); c['rate']=c.disp/(c.dt/60)
c['frat']=g.groupby('i').psfFlux.max()/g.groupby('i').psfFlux.min(); c['nb']=g.groupby('i').band.nunique()
c['dlogf']=l.psfFlux/f.psfFlux
e=pd.read_parquet('work/expo.parquet'); e=e[e.n>=3].reset_index(drop=True)
T=cKDTree(e[['X','Y','Z']].values)
ra,de=np.radians(c.ra),np.radians(c.dec); P=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)]
R=2*np.sin(np.radians(0.105)/2); en,em=e.night.values,e.mjd.values
cov=np.zeros((len(c),6)); I=e.index.values
for k in range(0,len(c),20000):
    L=T.query_ball_point(P[k:k+20000],R,workers=4); ln=np.array([len(x) for x in L]); ii=np.repeat(np.arange(len(L))+k,ln); jj=np.concatenate([np.array(x,int) for x in L]) if ln.sum() else np.zeros(0,int)
    o=en[jj]!=c.night.values[ii]; d=em[jj]-c.a.values[ii]
    B=lambda m: np.bincount(ii[m]-k,minlength=len(L))
    u=np.unique(np.c_[ii[o],en[jj][o]],axis=0)
    cov[k:k+20000]=np.c_[B(o),np.bincount(u[:,0].astype(int)-k,minlength=len(L)),B(~o),B(o&(d<0)&(d>-10)),B(o&(d>0)&(d<10)),B(o&(abs(d)<3))]
c[['cov_oth','cov_nights','cov_same','cov_pre10','cov_post10','cov_3d']]=cov.astype(int)
c.to_parquet('work/c2.parquet'); print(time.time()-t0)
pd.set_option('display.width',200)
print(c[['n','dt','snr','rel','relmin','mag','disp','dispsig','rate','frat','nb','same_all','cov_oth','cov_nights','cov_same','cov_3d']].describe(percentiles=[.05,.25,.5,.75,.95]).round(2).T.to_string())
print('by night',c.night.value_counts().head(15).to_dict())
for lab,m in {'all':c.n>0,'dispsig<3':c.dispsig<3,'+dt>5':(c.dispsig<3)&(c.dt>5),'+relmin>.7':(c.dispsig<3)&(c.dt>5)&(c.relmin>.7),'+cov other nights>=3':(c.dispsig<3)&(c.dt>5)&(c.relmin>.7)&(c.cov_nights>=3),'+snr>10':(c.dispsig<3)&(c.dt>5)&(c.relmin>.7)&(c.cov_nights>=3)&(c.snr>10),'short dt<5 full':(c.dispsig<3)&(c.dt<=5)&(c.relmin>.7)&(c.cov_nights>=3)&(c.snr>10)}.items(): print(lab,m.sum())
