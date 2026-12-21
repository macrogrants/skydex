"""Stream last part of two public DESI forFA tables, keeping QSO fields only."""
from download import u
import requests,io,sys,time
import numpy as np
from pathlib import Path
from astropy.io import fits
sess=requests.Session()
def fetch(url,b,n):
 for i in range(5):
  try:
   with sess.get(url,headers={'Range':f'bytes={b}-{b+n-1}'},timeout=60,stream=True) as r:
    if r.status_code!=206:raise ValueError(r.status_code)
    assert r.headers['Content-Range'].startswith('bytes '+str(b)+'-')
    raw=r.content;assert len(raw)==n
    return raw
  except Exception as e:print('retry',b,repr(e)[:80],flush=True);time.sleep(2+i)
 raise IOError(url)
def extract(k,folder):
 url=u+f'forFA{k}.fits'
 buf=io.BytesIO(fetch(url,0,14400));fits.Header.fromfile(buf);h=fits.Header.fromfile(buf)
 offset=buf.tell();n=h['NAXIS2'];length=h['NAXIS1']
 assert length==158 and [h['TTYPE'+str(i)] for i in (1,2,3,5,8,11)]==['RA','DEC','TRUEZ','RSDZ','DESI_TARGET','TARGETID']
 dtype=np.dtype(dict(names=['ra','dec','true','rsd','type','tid'],formats=['>f4']*4+['>i8','>i8'],offsets=[0,4,8,16,36,60],itemsize=158))
 # 5 four-byte words then 5 int64s precede targetid
 parts=[]
 for stop in range(n,n-5500000,-200000):
  start=stop-200000
  part=folder/f'truth{k}-{start}.npy'
  if not part.exists():
   raw=fetch(url,offset+length*start,length*(stop-start))
   d=np.frombuffer(raw,dtype=dtype)
   v=d[d['type']==4];a=np.rec.fromarrays([v[col].astype(float if col!='tid' else 'i8') for col in ['ra','dec','true','rsd','tid']],names='ra,dec,true,rsd,tid')
   np.save(part,a)
  a=np.load(part)
  print(k,start,len(a),np.round(np.quantile(a['true'],[0,.5,1]),4) if len(a) else '',flush=True)
  if not len(a) and parts:break
  if len(a):parts.append(a)
 if parts:np.save(folder/f'truth{k}.npy',np.concatenate(parts))
if __name__=='__main__':
 for k in (0,1):extract(k,Path(sys.argv[1]))
