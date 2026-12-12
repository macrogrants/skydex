import json,sys,urllib.request,urllib.parse,concurrent.futures,hashlib,time
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
R=Path(__file__).parent
RA,DEC=13.8001418,-37.7346935
names=sorted({m['expname'] for p in R.glob('*_asn.json')for a in json.loads(p.read_text())['products']for m in a['members'] if m['exptype']=='science'})
def get(url,s,e):
 for n in range(3):
  try:
   req=urllib.request.Request(url,headers={'Range':f'bytes={s}-{e}','User-Agent':'c5 native JWST research/1.0'})
   with urllib.request.urlopen(req,timeout=60)as f:
    assert f.status==206
    assert f.headers['Content-Range'].startswith(f'bytes {s}-{e}/')
    b=f.read();assert len(b)==e-s+1;return b
  except Exception:
   if n==2:raise
   time.sleep(1)
def parsehdr(b,pos=0):
 start=pos
 while pos<len(b):
  z=b[pos:pos+2880];pos+=2880
  if any(z[i:i+8]==b'END     'for i in range(0,len(z),80)):
   return fits.Header.fromstring(b[start:pos].decode('ascii')),pos
 raise ValueError('header too long')
def go(name):
 out=R/'headers'/name.replace('.fits','.json');out.parent.mkdir(exist_ok=True)
 if out.exists():return json.loads(out.read_text())
 u='https://mast.stsci.edu/api/v0.1/Download/file?uri='+urllib.parse.quote('mast:JWST/product/'+name)
 b=get(u,0,65535);p,pos=parsehdr(b);h,scipos=parsehdr(b,pos)
 assert h['EXTNAME']=='SCI';w=WCS(h);x,y=map(float,w.world_to_pixel_values(RA,DEC));inside=(-.5<=x<h['NAXIS1']-.5 and -.5<=y<h['NAXIS2']-.5)
 q=dict(file=name,url=u,headers={'PRIMARY':p.tostring(sep='\n',padding=False),'SCI':h.tostring(sep='\n',padding=False)},sci_offset=scipos,pixel=[x,y],inside=inside,date=p.get('DATE-OBS'),time=p.get('TIME-OBS'),expstart=p.get('EXPSTART'),expend=p.get('EXPEND'),effexptm=p.get('EFFEXPTM'),detector=p.get('DETECTOR'),filter=p.get('FILTER'),shape=[h['NAXIS2'],h['NAXIS1']],unit=h.get('BUNIT'),pixar=h.get('PIXAR_SR',p.get('PIXAR_SR')),sha256_first64k=hashlib.sha256(b).hexdigest())
 out.write_text(json.dumps(q,indent=2));return q
if __name__=='__main__':
 if len(sys.argv)>1:names=names[:int(sys.argv[1])]
 res=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  for f in concurrent.futures.as_completed([pool.submit(go,n)for n in names]):
   try:
    q=f.result();res.append(q)
    if q['inside']:print('COVERED',q['file'],q['date'],q['time'],q['pixel'],flush=True)
    elif len(res)%32==0:print('checked',len(res),'/',len(names),flush=True)
   except Exception as e:print('FAILED',repr(e),flush=True)
 (R/'inventory.json').write_text(json.dumps(res,indent=2));print('DONE',len(res),'covered',sum(q['inside']for q in res),flush=True)
