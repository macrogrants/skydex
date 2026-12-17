import pandas as pd, numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
def rd(f):
    d=pd.read_csv(f,sep='\t',comment='#',skiprows=0,dtype=str)
    d=d.iloc[2:].reset_index(drop=True)
    d.columns=[c.strip() for c in d.columns]
    return d.apply(lambda s:s.str.strip())
idn=rd('ident.tsv'); ab=rd('rrabc.tsv'); da=rd('rrda.tsv')
idn=idn[idn.Star.str.len()>0]
c=SkyCoord(idn.RAJ2000.values,idn.DEJ2000.values,unit=(u.hourangle,u.deg))
idn['ra']=c.ra.deg; idn['dec']=c.dec.deg
ab=ab.rename(columns={'Per':'P_ogle','<Imag>':'I','Iamp':'Iamp'})
da=da.rename(columns={'Per1O':'P_ogle','<Imag>':'I','Iamp1O':'Iamp'})
og=idn.merge(pd.concat([ab[['Star','P_ogle','I','Iamp']],da[['Star','P_ogle','I','Iamp','PerF']]]),on='Star',how='left')
for k in ['P_ogle','I','Iamp','PerF']: og[k]=pd.to_numeric(og[k],errors='coerce')
og.to_parquet('ogle_field.parquet')
g=pd.read_csv('gaia.csv'); g['P_gaia']=g.pf.fillna(g.p1_o); g.to_parquet('gaia_field.parquet')
r=pd.read_parquet('rrl_v1.parquet')
rc=SkyCoord(r.ra.values*u.deg,r.dec.values*u.deg)
for name,cat in [('ogle',og),('gaia',g)]:
    cc=SkyCoord(cat.ra.values*u.deg,cat.dec.values*u.deg)
    i,s,_=rc.match_to_catalog_sky(cc)
    print(name,'sep quantiles arcsec',np.percentile(s.arcsec,[10,50,75,90]).round(2))
    r[f'{name}_sep']=s.arcsec; r[f'{name}_idx']=i
r.to_parquet('r_sep.parquet')
print(len(og), og.Type.value_counts().to_dict(), len(g))
