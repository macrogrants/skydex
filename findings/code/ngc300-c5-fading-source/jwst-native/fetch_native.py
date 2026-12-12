import json,concurrent.futures,hashlib,warnings
from pathlib import Path
import numpy as np
from astropy.io import fits
from inventory import get,parsehdr
warnings.filterwarnings('ignore');R=Path(__file__).parent

def run(q):
 out=R/'cutouts'/q['file'].replace('.fits','.npz');out.parent.mkdir(exist_ok=True)
 if out.exists():return q['file']
 url=q['url']; assert hashlib.sha256(get(url,0,65535)).hexdigest()==q['sha256_first64k'], 'Archive header changed; refresh metadata before reusing offsets'
 p=fits.Header.fromstring(q['headers']['PRIMARY'],sep='\n');h=fits.Header.fromstring(q['headers']['SCI'],sep='\n');pos=q['sci_offset'];extensions={'SCI':(h,pos)}
 for _ in range(10):
  size=abs(h['BITPIX'])//8
  if h.get('NAXIS',0):
   for n in range(1,h['NAXIS']+1):size*=h[f'NAXIS{n}']
  else:size=0
  size=(size+h.get('PCOUNT',0))*h.get('GCOUNT',1);pos+=((size+2879)//2880)*2880
  raw=get(url,pos,pos+16383);h,end=parsehdr(raw);pos+=end;key=h.get('EXTNAME','')
  extensions[key]=(h,pos)
  if key=='AREA':break
 x,y=q['pixel'];half=320;nx=2048;ny=2048;x1=max(0,int(x)-half);x2=min(nx,int(x)+half+1);y1=max(0,int(y)-half);y2=min(ny,int(y)+half+1);arr={}
 for key in ['SCI','ERR','DQ','AREA']:
  if key not in extensions:continue
  h,pos=extensions[key];nx=h['NAXIS1'];bp=abs(h['BITPIX'])//8;dt={-32:'>f4',-64:'>f8',32:'>i4',16:'>i2',8:'u1'}[h['BITPIX']]
  b=get(url,pos+y1*nx*bp,pos+y2*nx*bp-1);a=np.frombuffer(b,dtype=dt).reshape(y2-y1,nx)[:,x1:x2].copy()
  if key=='DQ':a=a.astype(np.int64)
  else:a=a.astype(float)*h.get('BSCALE',1)+h.get('BZERO',0)
  arr[key]=a
 np.savez_compressed(out,**arr)
 qq=dict(q,origin=[x1,y1],extensions={k:dict(offset=v[1],header=v[0].tostring(sep='\n',padding=False))for k,v in extensions.items()},cutout_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),cutout_shape=list(arr['SCI'].shape),finite=int(np.isfinite(arr['SCI']).sum()))
 out.with_suffix('.json').write_text(json.dumps(qq,indent=2));print('FETCHED',q['file'],q['date'],q['time'],qq['cutout_shape'],flush=True);return q['file']
if __name__=='__main__':
 qs=[json.loads(p.read_text())for p in (R/'headers').glob('*.json')];qs=[q for q in qs if q['inside']]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  for f in concurrent.futures.as_completed([pool.submit(run,q)for q in qs]):
   try:f.result()
   except Exception as e:print('FAILED',repr(e),flush=True)
