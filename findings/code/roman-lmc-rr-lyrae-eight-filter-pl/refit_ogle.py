import os
import numpy as np, pandas as pd, sys, concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrl2
from astropy.coordinates import SkyCoord; import astropy.units as u
og=pd.read_parquet('ogle_field.parquet'); g=pd.read_parquet('gaia_field.parquet')
r=pd.read_parquet('rrl_fit.parquet')
rc=SkyCoord(r.ra.values*u.deg,r.dec.values*u.deg)
i,s,_=rc.match_to_catalog_sky(SkyCoord(og.ra.values*u.deg,og.dec.values*u.deg)); m=s.arcsec<1
r['ogle_sep']=s.arcsec; r['ogle_id']=np.where(m,og.Star.values[i],None); r['ogle_type']=np.where(m,og.Type.values[i],None)
r['ogle_period']=np.where(m,og.P_ogle.values[i],np.nan); r['ogle_I']=np.where(m,og.I.values[i],np.nan); r['ogle_Iamp']=np.where(m,og.Iamp.values[i],np.nan)
i,s,_=rc.match_to_catalog_sky(SkyCoord(g.ra.values*u.deg,g.dec.values*u.deg)); m=s.arcsec<1
r['gaia_source_id']=np.where(m,g.source_id.values[i],-1); r['gaia_type']=np.where(m,g.best_classification.values[i],None); r['gaia_period']=np.where(m,g.P_gaia.values[i],np.nan)
print('candidates',len(r),'OGLE matched',r.ogle_id.notna().sum(),'Gaia matched',(r.gaia_source_id>0).sum())
def job(a): sid,p=a; return rrl2.one(sid,1.0/p)
todo=[(a,b) for a,b in zip(r.source_id,r.ogle_period) if np.isfinite(b)]
with cf.ProcessPoolExecutor(4) as ex: rows=[x for x in ex.map(job,todo,chunksize=8) if x is not None]
f=pd.DataFrame(rows).set_index('source_id')
r=r.set_index('source_id'); r['period_roman']=r.period
cols=[c for c in f.columns if c in r.columns]
r.loc[f.index,cols]=f[cols]
r['period_source']=np.where(r.index.isin(f.index),'OGLE-IV','Roman')
r.reset_index().to_parquet('rrl_fit_ogle.parquet'); print('refit',len(f))
