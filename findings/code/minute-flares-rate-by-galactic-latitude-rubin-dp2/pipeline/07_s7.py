import numpy as np,pandas as pd
from scipy.spatial import cKDTree
pd.set_option('display.width',260,'display.max_columns',50)
k=pd.read_parquet('work/c5.parquet').reset_index(names='i'); G=pd.read_parquet('work/gaia.parquet').drop_duplicates(); N=pd.read_parquet('work/nsc.parquet').drop_duplicates()
X=lambda r,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(r)),np.cos(np.radians(d))*np.sin(np.radians(r)),np.sin(np.radians(d))]*206265
P=X(k.ra.values,k.dec.values); TG=cKDTree(X(G.ra.values,G.dec.values)); TN=cKDTree(X(N.ra.values,N.dec.values))
g=G.phot_g_mean_mag.values
def br(rad,lim): return np.array([any(g[x]<lim for x in L) for L in TG.query_ball_point(P,rad)])
k['bright']=br(2.5,17.5)|br(6,14.5)|br(11,12)
d,j=TG.query(P); k['gd']=d; 
for c in ('phot_g_mean_mag','bp_rp','parallax','parallax_error','pmra','pmdec'): k['G_'+c]=np.where(d<1.5,G[c].values[np.minimum(j,len(G)-1)],np.nan)
d,j=TN.query(P); k['nd']=d
for c in ('gmag','rmag','imag','zmag','class_star','ndet'):
    v=N[c].values[np.minimum(j,len(N)-1)].astype(float); k[c]=np.where((d<1.5)&(v<90),v,np.nan)
k['ri']=k.rmag-k.imag; k['iz']=k.imag-k.zmag
print('near bright star',k.bright.sum()); z=k[~k.bright].copy()
z['cls']=np.select([z.nd>3,z.nd>1.5,(z.ri>.9)|(z.iz>.45)|(z.G_bp_rp>2),(z.ri<=.9)],['none3','offset','red','blue'],'unknown')
for lab,m in (('all',z.b.abs()>0),('|b|>15',z.b.abs()>15),('|b|>25',z.b.abs()>25)): print(lab,m.sum(),z.cls[m].value_counts().to_dict())
k.to_parquet('work/k7.parquet'); z.to_parquet('work/z7.parquet')
cols=['i','ra','dec','b','night','n','ncb','dt','snr','mag','contrast','cpre','cpost','nb','disp','rel','relmin','nd','gmag','rmag','ri','iz','class_star','G_parallax','cov_nights','cls']
for cl in ('red','none3','blue','offset','unknown'):
    s=z[(z.cls==cl)&(z.b.abs()>15)].sort_values('snr',ascending=False); print('\n##',cl,len(s)); print(s[cols].head(22).round(2).to_string(index=False))
