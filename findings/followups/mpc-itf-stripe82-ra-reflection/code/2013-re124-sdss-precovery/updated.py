"""Offline checks by default. --raw regenerates all measurements from public inputs."""
import os,sys
from pathlib import Path
import requests,hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
os.chdir(Path(__file__).resolve().parent)
from verify import verify,orbit_test
from coadd import reduce

def grab(row):
 p=Path(row.file)
 if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==row.sha256:return
 p.parent.mkdir(exist_ok=True)
 r=requests.get(row.url,timeout=100);r.raise_for_status()
 if hashlib.sha256(r.content).hexdigest()!=row.sha256:
  if not (p.name.startswith('horizons') or p.suffix=='.tsv' or p.name.endswith('p.fits')):
   raise ValueError(p)
  print('Dynamic archive response, check replay',p)
 p.write_bytes(r.content)

def raw():
 with ThreadPoolExecutor(3) as pool:list(pool.map(grab,pd.read_csv('new_sources.csv').itertuples()))
 orbit_test(True)
 from register import measure
 from extrapolate import build
 from cfht import collect
 from addfit import check
 from earlier import measure as early
 from motion import test
 measure();build();collect();check();early(np.load('cfstate.npy'));test()
def checks():
 verify();reduce()
 c=pd.read_csv('calibrated.csv')
 assert np.allclose(c.east,[-.662,-.501,-.364],atol=.01)
 assert np.allclose(c.east-c.cfhtE,[-.300,-.201,-.121],atol=.01)
 m=pd.read_csv('megacam.csv')
 d=m[m.year.eq(2010)&m.z.notna()].sort_values('t')
 assert len(d)==7
 east=(d.ra_obs-d.ra)*3600*np.cos(np.radians(d.dec))
 north=(d.dec_obs-d.dec)*3600
 assert np.max(np.hypot(east,north))<.20
 span=24*np.ptp(d.t)
 delta=np.array([np.diff(d.ra_obs.values[[0,-1]])[0]*np.cos(np.radians(d.dec.mean())),np.diff(d.dec_obs.values[[0,-1]])[0]])*3600
 print('CFHT motion arcsec',delta,'span hours',span,'rate',delta/span)
 assert 3.07<np.linalg.norm(delta)<3.12
 z=pd.read_csv('megacontrols.csv')[d.image].dropna()
 assert np.allclose(z.iloc[0],d.z,atol=.001)
 print('CFHT complete controls',len(z)-1)
 assert len(z)>=720 and z.iloc[0].min()>12
 for z1 in [z.median(1),z.mean(1),z.min(1)]:
  print('CFHT target, max shift',z1.iloc[0],z1.iloc[1:].max())
 z1=z.min(1);assert z1.iloc[1:].max()<5
 g=pd.read_csv('early.csv');print(g[['run','band','score','controls_ge']])
 assert np.allclose(g[g.band.isin(['r','g'])].score,[3.497,3.524,3.349,4.163],atol=.03)
if __name__=='__main__':
 if '--raw' in sys.argv:raw()
 checks()
