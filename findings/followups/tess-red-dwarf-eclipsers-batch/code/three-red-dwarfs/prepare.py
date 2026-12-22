"""Rebuild ZTF and Gaia tables in the working directory. For LP use lp/extract.py."""
import hashlib, json, sys, tempfile, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,SkyCoord
from astropy.constants import c
import astropy.units as u

out=Path.cwd()
sources=json.loads(Path(__file__).with_name('sources.json').read_text())
tmp=tempfile.TemporaryDirectory()
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tmp.name)
for name,meta in sources.items():
    file=base/name
    if len(sys.argv)==1:
        with urllib.request.urlopen(meta['url'],timeout=180) as response:
            file.write_bytes(response.read())
    if hashlib.sha256(file.read_bytes()).hexdigest()!=meta['sha256']:
        print('Archive bytes changed (check ordering, release or ZIP metadata):',name)

g=pd.read_csv(base/'233466569field.csv').sort_values('dec',ascending=False)
assert len(g)==2 and str(g.source_id.iloc[0])=='1388863407004882432'
assert g.source_id.iloc[1]==1388863200846451840
def fieldpairs():
 d=pd.read_csv(base/'233466569ztf.csv')
 print('Raw ZTF count',len(d))
 epoch=Time(d.mjd.to_numpy(),format='mjd',scale='utc')
 da=epoch.jyear-2017.5
 dist=[]
 for row in g.itertuples():
  x=(d.ra-row.ra)*np.cos(np.deg2rad(row.dec))*3600-row.pmra*da/1000
  y=(d.dec-row.dec)*3600-row.pmdec*da/1000
  dist.append(np.hypot(x,y))
 d['sep']=np.minimum(*dist);d['star']=np.where(dist[0]<dist[1],'N','S')
 d=d[(d.sep<1.)&(d.catflags==0)&(d.magerr>0)&(d.magerr<.1)&np.isfinite(d.mag)].copy()
 d=d[d.groupby('oid').mag.transform('size')>20].copy()
 assert d.groupby('oid').star.nunique().max()==1
 print('Clean and matched separately, rows, separation 99% arcsec',len(d),round(d.sep.quantile(.99),3))
 d['delta']=d.mag-d.groupby('oid').mag.transform('median')
 keys=['field','filtercode','expid','mjd']
 e=d[d.star=='N'].merge(d[d.star=='S'],on=keys,suffixes=('_N','_S'),validate='one_to_one')
 x=Time(e.mjd.to_numpy(),format='mjd',scale='utc')
 star=SkyCoord(g.ra.iloc[0],g.dec.iloc[0],unit='deg')
 e['from_mjd']=x.tdb.jd-2457000+(get_body_barycentric('earth',x).dot(star.cartesian)/c).to_value(u.day)
 e['t']=Time(e.hjd_N.to_numpy(),format='jd',scale='utc').tdb.jd-2457000+(get_body_barycentric('sun',x).dot(star.cartesian)/c).to_value(u.day)
 dt=(e.t-e.from_mjd)*86400
 print('HJD minus MJD after conversion (s), median and max residual after subtracting half-exposure',dt.median(),max(abs(dt-e.exptime_N/2)))
 e['night']=np.floor(e.mjd-.5).astype(int)
 e['diff']=e.delta_N-e.delta_S
 print('Paired ZTF exposures, nights, MJD range',len(e),e.night.nunique(),e.mjd.min(),e.mjd.max())
 e[['field','filtercode','mjd','t','night','delta_N','delta_S']].to_csv(out/'ztf.csv',float_format='%.8f',index=False)

fieldpairs()
q=pd.read_csv(base/'94917984.zip')
assert (q.source_id==872560023937529984).all()
q=q[(q.g_n_obs>=5)&np.isfinite(q.g_flux)].copy()
q['t']=Time(q.g_obs_time.to_numpy(),2455197.5,format='jd',scale='tcb').tdb.jd-2457000
q[['transit_id','t','g_flux','bp_flux','rp_flux','g_n_obs','phot_ccd_proc_flags']].to_csv(out/'gaia.csv',index=False)
