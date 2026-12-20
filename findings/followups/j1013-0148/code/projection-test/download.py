from pathlib import Path
import requests,hashlib,time,sys,re
u='https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/mocks/AbacusSummit/dark/v4.2/'
def load(f):
 p=Path(f.replace('/','_'))
 if p.exists():return
 for i in range(3):
  try:
   with requests.get(u+f,timeout=65,stream=True) as r:
    r.raise_for_status()
    with open(str(p)+'.tmp','wb') as z:
     for b in r.iter_content(1024*1024):z.write(b)
   a=Path(str(p)+'.tmp')
   assert a.stat().st_size>10**7 and a.stat().st_size%2880==0
   a.rename(p)
   with p.open('rb') as g:print(f,p.stat().st_size,hashlib.file_digest(g,'sha256').hexdigest(),flush=True)
   return
  except Exception as e:print(str(e)[:130],flush=True);time.sleep(2+i)
if __name__=='__main__':
 for f in sys.argv[1:]:load(f)
