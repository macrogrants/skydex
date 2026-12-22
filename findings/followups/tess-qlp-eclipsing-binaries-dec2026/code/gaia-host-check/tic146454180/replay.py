"""Recompute eclipse-window and control contrasts without network access."""
from pathlib import Path
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent
q=pd.read_csv(root/'visits.csv',index_col='transit_id')
f=pd.read_csv(root/'fits.csv').groupby('transit_id').median(numeric_only=True)
for key in ['rg','rm']:
    assert np.allclose(q[key],f[key].reindex(q.index),equal_nan=True)
p=5.628564
e=2460762.6033
z=(q.t-e)/p
primary=abs(z-z.round())*p*24<=1.53
assert (primary==q.primary).all()
m=q[['bp','rp']].max(axis=1)
print('BP/RP visits',len(q),'central joint ranks',m.rank()[primary].to_list())
print(q.loc[primary,['p','bp','rp','g','angle','dl','nccd','rg','rm']].round(5).to_string())
for name,mask in [('all',~primary),('flag cut',~primary&(q.af0==9)&(q.nccd>=6))]:
    for key in ['rg','rm']:
        x=q.loc[mask,key].dropna()
        print(name,key,'N, median, controls below each event',len(x),round(x.median(),5),[int((x<a).sum()) for a in q.loc[primary,key]])
print('Use check.py for full image fitting and the field comparison.')
