"""Reconstruct the two bundled analysis inputs from public table downloads.
See METHODS.md for file names and URLs. Uses no network and never edits the sources.
"""
from pathlib import Path
import argparse,io,gzip
import pandas as pd
import numpy as np
from conservation import BASE

def extract(p,d):
    y=pd.read_fwf(p/'yan1',skiprows=23,widths=[17,5,5,5],names=['host','age','bAge','BAge'])
    t=pd.read_fwf(p/'yan2',skiprows=29,widths=[19,9,7,6,9,16,6,6,7,6,6,2],
        names='source_id dpres dmin dv tesc host pesc tc tp mwd mi label'.split(),dtype={'source_id':'int64'})
    t['row']=np.arange(1,len(t)+1)
    with gzip.open(p/'hr24.tsv.gz','rt') as f:
        lines=[l for l in f.read().splitlines() if l.strip() and not l.startswith('#')]
    h=pd.read_csv(io.StringIO(chr(10).join(lines[:1]+lines[3:])),sep=chr(9),skipinitialspace=True)
    h=h['Name RA_ICRS DE_ICRS pmRA pmDE Plx e_Plx e_pmRA e_pmDE dist50 RV e_RV n_RV'.split()].copy()
    h.columns='host cra cdec cpe cpn cplx ecplx ecpe ecpn d50 crv ecrv ncrv'.split()
    h['host']=h.host.str.strip()
    a=t.merge(y,on='host',how='left').merge(h,on='host',how='left')
    a=a.merge(pd.read_csv(p/'yan3.csv'),on='source_id',how='left')
    b=a[['row','d50','ncrv','ruwe']].copy()
    cols='ra dec parallax tentative_parallax_bias pmra pmdec ruwe unreliable_astrometry blended'.split()
    g=pd.read_csv(p/'yan4.csv',float_precision='round_trip').set_index('source_id')
    b=b.join(g.reindex(t.source_id)[cols].set_index(t.index).add_prefix('dr4_'))
    cols='row host source_id label age dmin dv tesc pesc cra cdec cplx cpe cpn crv ecplx ecpe ecpn ecrv ra dec parallax pmra pmdec parallax_error pmra_error pmdec_error pmra_pmdec_corr parallax_pmra_corr parallax_pmdec_corr'.split()
    assert len(a)==476 and a.source_id.nunique()==462 and a.host.nunique()==175
    assert a.drop(columns=['label'])[list(set(cols)-{'label'})].notna().all().all()
    d.mkdir(parents=True,exist_ok=True)
    assert d.resolve()!=BASE
    for table,file in [(a[cols],'inputs.csv'),(b,'alternate.csv')]:
        table.to_csv(d/file,index=False)
        pd.testing.assert_frame_equal(pd.read_csv(BASE/file),pd.read_csv(d/file),rtol=1e-12,atol=1e-12)
        print('Matched',file)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    extract(args.source,args.output)
