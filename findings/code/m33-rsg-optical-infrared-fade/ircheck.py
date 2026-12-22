import numpy as np,pandas as pd
from pathlib import Path
from astropy.time import Time
from scipy.spatial import cKDTree
def readir(n):
    x=Path('input/'+n+'.tbl')
    cols=next(r for r in x.open() if r.startswith('|')).replace('|',' ').split()
    y=pd.read_csv(x,sep=r'\s+',skiprows=next(j for j,s in enumerate(x.open()) if s.startswith('|'))+4,header=None,names=cols,na_values=['null'],dtype={'cc_flags':str,'moon_masked':str,'ph_qual':str,'scan_id':str})
    assert len(y)==int(x.read_text().splitlines()[2].split('=')[1])
    y=y.sort_values('mjd').reset_index(drop=True)
    y['season']=(y.mjd.diff()>45).cumsum()
    return y
