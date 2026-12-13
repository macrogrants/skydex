from pathlib import Path
import requests, hashlib
def download(name,url):
    path=Path(name)
    if not path.exists():
        r=requests.get(url,timeout=150)
        r.raise_for_status()
        path.write_bytes(r.content)
    raw=path.read_bytes()
    print(name,hashlib.sha256(raw).hexdigest())
    return raw
import csv
stars=list(csv.DictReader(open("findings/code/ztf-auriga-five-new-variables/catalog.csv")))
download('744215400018835.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400018835&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps1.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.431969&dec=49.918133&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744210200003054.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744210200003054&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps2.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=82.32692&dec=49.411167&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744215400014187.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400014187&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps3.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.027252&dec=50.079041&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744215400004683.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744215400004683&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps4.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=81.233284&dec=50.430714&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
download('744211100024350.csv','https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID=744211100024350&FORMAT=CSV&BAD_CATFLAGS_MASK=32768')
download('ps5.csv','https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?ra=80.821602&dec=49.310955&radius=0.0002777777777777778&columns=%5BobjID%2CobsTime%2CfilterID%2CpsfFlux%2CpsfFluxErr%2CpsfQfPerfect%2Cra%2Cdec%2CexpTime%5D')
import xml.etree.ElementTree as ET
for idx,row in enumerate(stars,1):
    path=Path(f'g{idx}.tbl')
    if path.exists():continue
    params={'catalog': 'neowiser_p1bs_psd', 'spatial': 'Cone', 'objstr': '81.431969 49.918133', 'radius': 3, 'radunits': 'arcsec', 'outfmt': 6, 'selcols': 'ra,dec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,moon_masked,cc_flags,nb,w1rchi2,w2rchi2'}
    params['objstr']=row['ra_deg']+' '+row['dec_deg']
    r=requests.get('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query',params=params,timeout=90)
    r.raise_for_status()
    url=ET.fromstring(r.content).findtext('output/outASCII','').strip()
    assert url.startswith('https://irsa.ipac.caltech.edu')
    download(path,url)

import numpy as np
from astropy.table import Table
from astropy.time import Time
from astropy.coordinates import SkyCoord,get_body_barycentric
import astropy.units as u
rng=np.random.default_rng(75431)
def X(phi):
 a=2*np.pi*phi[...,None]*np.arange(1,7)
 return np.concatenate([np.cos(a),np.sin(a)],axis=-1)
for i,s in enumerate(stars[:5],1):
 p,t0=float(s['P_d']),float(s['T0_HMJD_min'])
 z=np.genfromtxt(s['ztf_oid_r']+'.csv',names=True,delimiter=',')
 z=z[(z['catflags']==0)&(z['magerr']>0)]
 x=X((z['hjd']-2400000.5-t0)/p)
 y=z['mag']
 ok=abs(y-np.median(y))<.3
 coef=np.linalg.lstsq(np.c_[x,np.ones(len(x))][ok],y[ok],rcond=None)[0][:-1]
 d=Table.read('g%d.tbl'%i,format='ascii.ipac')
 for band in ('w1','w2'):
  j=int(band[-1])-1
  err=d[band+'sigmpro'].filled(999) if hasattr(d[band+'sigmpro'],'filled') else d[band+'sigmpro']
  mask=(d['dist']<2)&(d['qual_frame']>0)&(d['nb']==1)&(d[band+'rchi2']<3)&(err>0)&(err<.2)&np.array([a[j]==b[j]=='0' for a,b in zip(d['cc_flags'],d['moon_masked'])])
  t,y=[np.array(d[k][mask]) for k in ['mjd',band+'mpro']]
  print(i,band,len(d),len(y),end=' ')
  if len(y)<35:print('insufficient');continue
  tt=Time(t,format='mjd',scale='utc')
  vec=get_body_barycentric('earth',tt)-get_body_barycentric('sun',tt)
  h=t+vec.xyz.to_value(u.au).T@SkyCoord(float(s['ra_deg']),float(s['dec_deg']),unit='deg').cartesian.xyz.value*499.005/86400
  ph=(h-t0)/p
  _,g=np.unique(np.floor(t/10),return_inverse=True)
  a=X(ph[None,:]+np.vstack([np.zeros(len(t)),rng.random((1999,g.max()+1))[:,g]]))@coef
  a-=a.mean(axis=1,keepdims=True)
  y=np.clip(y-np.median(y),-.35,.35)
  def score(y):
   beta=(a@y)/(a*a).sum(axis=1)
   r=(a@y)/np.linalg.norm(a,axis=1)/np.linalg.norm(y-y.mean())
   return round(beta[0].item(),3),round(r[0].item(),3),float(np.mean(r>=r[0]))
  print(round(t.min()),round(t.max()),len(set(g)),score(y),'inj3',score(y+3*a[0]))
  np.savetxt(f'phase{i}{band}.csv',np.c_[t,ph%1,y,a[0]],delimiter=',',header='mjd,phase,clipped_relative_mag,ztf_template')
  keep=np.arange(12)%2==1
  half=X(ph)[:,keep]@coef[keep]
  corr=lambda q,b:round(float(np.corrcoef(q,b)[0,1]),3)
  print('early late half min_leave_block',corr(y[t<58500],a[0,t<58500]),corr(y[t>=58500],a[0,t>=58500]),corr(y,half),min(corr(y[g!=k],a[0,g!=k]) for k in np.unique(g)))
