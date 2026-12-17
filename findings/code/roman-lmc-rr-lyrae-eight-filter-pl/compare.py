import pandas as pd, numpy as np
r=pd.read_parquet('r_sep.parquet'); og=pd.read_parquet('ogle_field.parquet'); g=pd.read_parquet('gaia_field.parquet')
R=1.0
mo=r.ogle_sep<R; mg=r.gaia_sep<R
r['ogle_id']=np.where(mo,og.Star.values[r.ogle_idx],None)
r['ogle_type']=np.where(mo,og.Type.values[r.ogle_idx],None)
r['ogle_period']=np.where(mo,og.P_ogle.values[r.ogle_idx],np.nan)
r['ogle_I']=np.where(mo,og.I.values[r.ogle_idx],np.nan)
r['gaia_source_id']=np.where(mg,g.source_id.values[r.gaia_idx],-1)
r['gaia_type']=np.where(mg,g.best_classification.values[r.gaia_idx],None)
r['gaia_period']=np.where(mg,g.P_gaia.values[r.gaia_idx],np.nan)
print('OGLE matches',mo.sum(),'of',len(r),' Gaia matches',mg.sum())
for k in ['ogle','gaia']:
    p=r[f'{k}_period']; m=p.notna()
    rel=(r.period[m]-p[m])/p[m]
    print(k,'n',m.sum(),'|dP/P|<0.1%:',(rel.abs()<1e-3).sum(),'<1%:',(rel.abs()<1e-2).sum(),'median |dP/P|',np.median(rel.abs()))
    # alias check
    bad=r[m & (rel.abs()>=1e-2)]
    print(bad[['source_id','type','period',f'{k}_period',f'{k}_type' if k=='ogle' else 'gaia_type','f146_amplitude']].assign(ratio=bad.period/bad[f'{k}_period']).to_string())
print(pd.crosstab(r.type,r.ogle_type.fillna('none')))
print('unmatched OGLE seps',r.ogle_sep[~mo].round(2).tolist())
r.to_parquet('r_xm.parquet')
