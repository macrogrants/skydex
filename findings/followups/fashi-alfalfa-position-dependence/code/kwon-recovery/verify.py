"""Cross-check selected rows directly against downloaded tables. Run build.py first."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('survey_cache')
sample=pd.read_csv(Path(__file__).with_name('audit_sample.csv'))
a=pd.read_csv(base/'alfalfa.csv').set_index('AGCNr')
f=pd.read_csv(base/'fashi2.csv').set_index('fashi_id')
t=pd.read_csv(base/'cross.csv').set_index('AGCNr')
def near(cat,ra,dec,vel,rkey,dkey,vkey):
    subset=cat[abs(cat[vkey]-vel)<=100]
    lat=np.radians(subset[dkey])
    hav=np.sin((lat-np.radians(dec))/2)**2+np.cos(lat)*np.cos(np.radians(dec))*np.sin(np.radians(subset[rkey]-ra)/2)**2
    dist=np.degrees(2*np.arcsin(np.sqrt(hav)))*3600
    return dist[dist<=180].sort_values()
for row in sample.itertuples():
    aa=a.loc[row.agc]
    assert (aa.RAdeg_HI,aa.DECdeg_HI,aa.Vhelio)==(row.ra,row.dec,row.cz)
    h=near(f,row.ra,row.dec,row.cz,'ra','dec','v_opt')
    ok=False
    if len(h):
        ff=f.loc[h.index[0]]
        reciprocal=near(a,ff.ra,ff.dec,ff.v_opt,'RAdeg_HI','DECdeg_HI','Vhelio')
        if reciprocal.index[0]==row.agc:
            ok=True
            assert row.fid==h.index[0] and abs(row.sep-h.iloc[0])<1e-5
    assert ok==pd.notna(row.fid)
    assert (row.agc in t.index)==pd.notna(row.t3)
    if row.agc in t.index:assert t.at[row.agc,'FASHI_ID']==row.t3
print(len(sample),'ALFALFA entries checked. Reciprocal matches and published associations reproduced.')
