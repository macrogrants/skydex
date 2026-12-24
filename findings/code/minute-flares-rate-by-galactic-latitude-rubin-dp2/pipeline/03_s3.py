import numpy as np,pandas as pd,time
from scipy.spatial import cKDTree
pd.set_option('display.width',230,'display.max_columns',40)
t0=time.time()
c=pd.read_parquet('work/c2.parquet')
c['s']=np.where(c.dispsig>0,np.sqrt(np.maximum((c.disp/c.dispsig)**2,1e-6)),.05)
c['rmax']=(c.disp+2*c.s)/(c.dt/60)
m=(c.dispsig<3)&(c.disp<.35)&(c.rmax<4)&(c.relmin>.5)&(c.cov_nights>=3)&(c.cov_same>=c.n)
c=c[m].reset_index(drop=True); print('stationary',len(c))
g=pd.read_parquet('work/good.parquet',columns=['diaObjectId','night','ra','dec'])
X=lambda r,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(r)),np.cos(np.radians(d))*np.sin(np.radians(r)),np.sin(np.radians(d))]
T=cKDTree(X(g.ra.values,g.dec.values)); as2=np.radians(1/3600)
L=T.query_ball_point(X(c.ra.values,c.dec.values),2*as2,workers=4); ln=np.array([len(x) for x in L]); ii=np.repeat(np.arange(len(L)),ln); jj=np.concatenate([np.array(x) for x in L])
on=g.night.values[jj]!=c.night.values[ii]; df=(g.diaObjectId.values[jj]!=c.diaObjectId.values[ii])
c['nb_oth']=np.bincount(ii[on],minlength=len(c)); c['nb_same']=np.bincount(ii[df&~on],minlength=len(c))
L=T.query_ball_point(X(c.ra.values,c.dec.values),20*as2,workers=4,return_length=True); c['n20']=L
c.to_parquet('work/c3.parquet'); k=c[(c.nb_oth==0)]
print('no neighbour other nights',len(k), 'and none same night',(k.nb_same==0).sum(), f'{time.time()-t0:.0f}s')
print(k[['n','dt','snr','mag','frat','nb','cov_same','cov_nights','cov_3d','cov_post10','n20','same_all']].describe(percentiles=[.05,.25,.5,.75,.95]).round(2).T.to_string())
print(k.night.value_counts().head(20).to_dict()); print(k.groupby('night').agg(cov=('cov_same','median')).T.iloc[:,:10])
print(k.sort_values('snr',ascending=False).head(25)[['ra','dec','night','n','cov_same','dt','snr','mag','relmin','frat','nb','cov_nights','cov_3d','n20','same_all']].round(3).to_string())
