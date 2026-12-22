"""Report from attached measurements, independent N-body refit, or full raw replay in a temporary workspace."""
from pathlib import Path
import sys, subprocess, shutil, tempfile, hashlib, json
import numpy as np
import pandas as pd
base=Path(__file__).resolve().parent
def check(d):
 p=pd.read_csv(d/'red.csv');r=pd.read_csv(d/'fit.csv')
 use=p[p.used]; obs=r[r.site=='W84']
 assert len(use)==len(obs)==17 and len(r)==35 and obs.night.nunique()==8
 assert np.max(np.abs(np.sort(use.mjd)-np.sort(obs.mjd)))<1.e-6
 assert np.allclose(use.sort_values('mjd')[['ra','dec']],obs[['ra','dec']],atol=1.e-7,rtol=0.)
 trials=pd.read_csv(d/'corridor.csv')
 f=pd.read_csv(d/'forced.csv')
 print('Rubin positions',len(r)-len(obs),'DECam',len(obs),'days',np.ptp(r.mjd.values))
 print('Combined per-axis RMS (arcsec)',np.sqrt(np.mean(r[['combined_east','combined_north']].values**2)))
 print('Search peak, maximum control',trials.score[0],trials.score[1:].max())
 assert trials.score[0]>trials.score[1:].max()
 for s in ('14','15','1'):
  z=f[[v for v in f.columns if v.startswith('c4d_'+s) and v[4:6] in ['14','15']]].clip(-6,6).median(axis=1)
  print(s,'score',z[0],'>= among 1023 controls',int((z[1:]>=z[0]).sum()))
 ps=pd.read_csv(d/'pscontrols.csv').clip(-4,4).mean(axis=1)
 print('Pan-STARRS1 mean and maximum offset mean',ps[0],ps[1:].max())
 assert ps[0]>ps[1:].max()
 print('Orbital elements (a,e,q,i)',json.load(open(d/'stats.json'))['combined']['elements'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p,url,digest,raw):
 src=raw/p
 if src.exists():
  if sha(src)!=digest:raise ValueError('Input checksum mismatch '+str(src))
  return
 if '--fetch' not in sys.argv:raise FileNotFoundError('Need the optional raw files or use --fetch for the public archive.')
 import requests
 src.parent.mkdir(exist_ok=True,parents=True)
 q=requests.get(url,timeout=180);q.raise_for_status();src.write_bytes(q.content)
 if sha(src)!=digest:
  if p.startswith('refs/'):print('VizieR response metadata can change. Verify the astrometry.',p)
  else:raise ValueError('Retrieved file differs '+p)
if __name__=='__main__':
 check(base)
 if '--orbit' in sys.argv or '--raw' in sys.argv:
  raw=base/'raw-vn47'
  raw.mkdir(exist_ok=True)
  load('de440s.bsp','https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp','c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2',raw)
  if '--raw' in sys.argv:
   for r in pd.read_csv(base/'manifest.csv').itertuples():load(r.path,r.url,r.sha256,raw)
   for entry in pd.read_csv(base/'psrecords.csv').itertuples():
    load('ps/'+entry.file,entry.url,entry.sha256,raw)
    (raw/'ps'/entry.file).with_suffix('.url').write_text(entry.url)
  with tempfile.TemporaryDirectory() as tmp:
   d=Path(tmp)
   for f in base.iterdir():
    if f.is_file():shutil.copy(f,d/f.name)
   for f in raw.iterdir():(d/f.name).symlink_to(f,target_is_directory=f.is_dir())
   def run(*args):subprocess.run([sys.executable,*args],cwd=d,check=True)
   if '--raw' in sys.argv:
    run('-c',"from trajectory import *; m=mpc(open('2025VN47.mpc'));s,c=fit(m,start('2025VN47'),sig=.08); np.savez('2025VN47.npz',s=s,cov=c)")
    for name in ['photo.py','measure.py','predict.py','reduce.py']:run(name)
    assert np.array_equal(pd.read_csv(d/'red.csv').used,pd.read_csv(base/'red.csv').used)
    for name in ['forced.csv']:
     assert np.allclose(pd.read_csv(d/name),pd.read_csv(base/name),equal_nan=True,atol=.03)
    out=np.load(d/'scores.npz')
    assert abs(out['peak']+.54)<.01 and np.allclose(out['total'].max(1),pd.read_csv(d/'corridor.csv').score,atol=.03)
   run('results.py')
   if '--raw' in sys.argv:
    run('psmeasure.py')
    assert np.allclose(pd.read_csv(d/'pscontrols.csv'),pd.read_csv(base/'pscontrols.csv'),atol=.005,equal_nan=True)
   assert np.max(abs(pd.read_csv(d/'fit.csv').combined_east-pd.read_csv(base/'fit.csv').combined_east))<.002
   check(d)
