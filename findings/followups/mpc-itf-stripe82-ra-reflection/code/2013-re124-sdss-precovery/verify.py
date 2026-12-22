"""Run as a script. --orbit downloads DE440s, --raw also retrieves 139 SDSS files."""
from pathlib import Path
import os,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
os.chdir(Path(__file__).resolve().parent)
from analysis import center
def fetch(x):
 import requests
 f=Path(x.file); f.parent.mkdir(exist_ok=True)
 if not f.exists():
  r=requests.get(x.url,timeout=90);r.raise_for_status();f.write_bytes(r.content)
 if hashlib.sha256(f.read_bytes()).hexdigest()!=x.sha256:raise RuntimeError(x.file)
def orbit_test(raw):
 a=pd.read_csv('sources.csv')
 with ThreadPoolExecutor(4) as e:list(e.map(fetch,(a if raw else a.iloc[:1]).itertuples()))
 from fit import obs,init,fit,calc
 from transforms import coords,extract,inverse
 y=init(pd.read_csv('elements.csv').iloc[0]);d=obs(Path('official.txt').read_text());b=obs(Path('isolated.txt').read_text(),True)
 x,r,e,s,chi,cov=fit(y,d);print('MPC fit',len(d),e,s,'RMS per coordinate',np.sqrt(np.mean(r*r)))
 print('Predicted minus corrected ITF positions, arcsec',calc(x,b)(x)[0])
 wt=np.array([.16]*len(d)+[.32]*len(b))
 x2,r2,e2,s2,chi2,cov2=fit(x,pd.concat([d,b]),wt)
 print('MPC plus ITF',e2,s2,'ITF residuals',r2[-4:])
 print('arcs in yr',np.ptp(d.mjd.values)/365.25,(d.mjd.max()-b.mjd.min())/365.25)
 train=d[d.site=='W84'];test=d[d.site=='G37']
 for dset,weight in [(train,np.full(len(train),.16)),(pd.concat([train,b]),np.array([.16]*len(train)+[.32]*len(b)))]:
  xx=fit(y,dset,weight)[0]
  residual=calc(xx,test)(xx)[0]
  print('retrospective G37 radial RMS',len(dset),np.sqrt(np.mean(np.sum(residual**2,axis=1))))
 f=pd.read_csv('fields.csv')
 ra,dec=coords(x,f.t.values);assert np.max(np.abs(ra-f.ra))<1e-6 and np.max(np.abs(dec-f.dec))<1e-6
 if raw:
  from astropy.io import fits
  from pixels import run,stamp_name,phot
  from local import local
  for n,g in f.groupby('run'):
   with fits.open(f'sdss/asTrans-{n:06d}.fit') as t:
    for row in g.itertuples():
     q=extract(t,n,row.cam,row.band,row.field)
     x1,y1=inverse(q,row.ra,row.dec)
     assert np.hypot(x1-row.x,y1-row.y)<.001
  run(f)
  z=np.load('measure.npz')
  assert np.max(abs(z['im'].reshape(len(f),-1)-np.loadtxt('stamps.csv',delimiter=',')))<.00001
  assert np.max(abs(z['z'].reshape(-1,2,1024).mean(axis=1)-np.loadtxt('controls.csv',delimiter=',')/1000))<.00051
  local()
  print('Off-night check in same patch')
  for row in pd.read_csv('extra.csv').itertuples():
   frame=fits.getdata('sdss/'+stamp_name(row.run,row.band,row.cam,row.field))
   z,im=phot(frame,row.x,row.y)
   print(row.run,row.band,'on' if row.primary else 'off',z[0])
def verify():
 d=pd.read_csv('measure.csv');I=np.loadtxt('stamps.csv',delimiter=',').reshape(-1,2,19,19).mean(axis=1)
 score=np.loadtxt('controls.csv',delimiter=',')/1000
 assert np.all(d.band.to_numpy().reshape(-1,2)==['r','i'])
 assert np.all(np.diff(d.run.values.reshape(-1,2),axis=1)==0)
 assert np.max(abs(d.z.values.reshape(-1,2).mean(axis=1)-score[:,0]))<.00051
 nights=d.iloc[::2];pred=pd.read_csv('summary.csv')
 for yr in [2005,2006,2007,0]:
  use=(nights.held&((nights.year==yr)|(yr==0))).values
  med=np.median(score[use],axis=0)
  x,y=center(np.median(I[use],axis=0))[:2];shift=np.array([y,x])*.396
  print(yr if yr else 'all',use.sum(),'target',med[0],'maximum of 1023 offsets',med[1:].max(),'offset in arcsec',shift)
  assert med[0]>med[1:].max()
  assert np.allclose(shift,pred.loc[pred.year==yr,['dRAcosDec_arcsec','dDec_arcsec']].values,atol=.001)
 p=pd.read_csv('local.csv').drop(columns='1').groupby('0').agg(['mean','size'])
 vals=p.loc[p[('2','size')]==2].values[:,::2]
 z=np.median(vals,axis=0)
 print('Two-sided',len(vals),'scans, target',z[40],'largest of 80 controls',np.delete(z,40).max())
 assert z[40]>np.delete(z,40).max()
if __name__=='__main__':
 if '--raw' in sys.argv or '--orbit' in sys.argv:orbit_test('--raw' in sys.argv)
 verify()
