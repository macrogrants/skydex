"""Load the full TAP harvest (data/tapall) as one detection table; UTC times, night index."""
import glob,numpy as np,pandas as pd
def load():
    fr=[x for x in (pd.read_pickle(f) for f in sorted(glob.glob('data/tapall/r*.pkl'))) if len(x)]
    d=pd.concat(fr,ignore_index=True).drop_duplicates(['oid','mjd']).astype({'ra':float,'dec':float,'mjd':float})
    d['night']=np.floor(d.mjd-0.6).astype(int)
    return d.reset_index(drop=True)
def points(d):
    """one point per single-night object: mean position/time"""
    g=d.groupby('oid').agg(ra=('ra','mean'),dec=('dec','mean'),t=('mjd','mean'),n=('mjd','size'),night=('night','first'),span=('mjd',np.ptp)).reset_index()
    return g
