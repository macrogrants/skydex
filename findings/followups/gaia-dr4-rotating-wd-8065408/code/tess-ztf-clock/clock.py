import requests,hashlib,csv
from pathlib import Path
targets={'eb':(95.168764,25.367277),'dav':(68.481506,68.121876),'mag':(184.736078,41.799974),'rot':(254.007206,46.817831)}
import numpy as np
from astropy.table import Table
from astropy.time import Time
from astropy.coordinates import get_body_barycentric,SkyCoord
import astropy.units as u
def bjd(mjd,key,scale='utc'):
 t=Time(mjd,format='mjd',scale=scale)
 return t.tdb.jd+get_body_barycentric('earth',t).xyz.to_value(u.au).T@SkyCoord(*targets[key],unit='deg').cartesian.xyz.value*499.005/86400

base=Path('.')
url='https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+254.007206+46.817831+0.00055&FORMAT=CSV&COLLECTION=ztf_dr24&BAD_CATFLAGS_MASK=32768'
path=Path('ztf_rot.csv')
if not path.exists():
    response=requests.get(url,timeout=120)
    response.raise_for_status()
    path.write_bytes(response.content)
print(url,hashlib.sha256(path.read_bytes()).hexdigest())
for k,slug,p,t0 in [('mag','magnetic-wd-3446528',.0122014396,2457919.790930),('rot','rotating-wd-8065408',.0245519414,2457980.781455)]:
 if k!='rot':continue
 z=list(csv.DictReader(open('ztf_'+k+'.csv')))
 d=list(csv.DictReader((base/'findings'/'code'/('gaia-dr4-'+slug)/'ztf_clean_phot.csv').open()))
 z=[r for r in z if int(r['catflags'])==0]
 hj=np.array([float(r['hjd']) for r in z])
 bj=bjd([float(r['mjd'])+float(r['exptime'])/172800 for r in z],k)
 matches=[]
 for row in d:
  j=np.argmin(abs(hj-2400000.5-float(row['mjd'])))
  if abs(hj[j]-2400000.5-float(row['mjd']))<.000006 and z[j]['filtercode']==row['flt']:
   matches.append((j,float(row['mjd']),float(row['bjd_tdb']),float(row['mag'])))
 assert len(matches)==len(d) and len(set(m[0] for m in matches))==len(d)
 j,hm,old,mags=np.array(matches).T
 j=j.astype(int)
 residual=(old-bj[j])*86400
 print(k,'bundled DR24 matched unique later',len(d),len(z),len(matches),len(set(j)),sum(hj>max(float(r['mjd']) for r in d)+2400000.50001))
 print('max HMJD diff s',abs(hm-hj[j]+2400000.5).max()*86400,'delta BJD sec',np.percentile(residual,[0,50,100]),'median abs mag change',np.median(abs(mags-[float(z[i]['mag']) for i in j])))
 for tt in [old,bj[j]]:
  bands=np.array([d1['filtercode'] for d1 in z])[j]
  w=1/np.hypot(.02,[float(z[i]['magerr']) for i in j])
  phase=(tt-t0)*2*np.pi/p
  x=np.c_[bands[:,None]==np.unique(bands),np.cos(phase),np.sin(phase)]*w[:,None]
  c=np.linalg.lstsq(x,w*mags,rcond=None)[0][-2:]
  print('semi-amplitude mag, minimum light phase',np.linalg.norm(c),np.arctan2(c[1],c[0])/(2*np.pi))
