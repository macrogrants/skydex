from pathlib import Path
import hashlib,csv,json,requests
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 for r in csv.DictReader(open('inputs.csv')):
  p=Path(r['file'])
  if len(p.parts)!=1 or p.name!=r['file']:raise ValueError('bad input path')
  if r['use']!='fit':continue
  if not p.exists():
   req=json.loads(r['request']) if r['request'] else None
   x=requests.get(r['url'],json=req,timeout=120);x.raise_for_status()
   if hashlib.sha256(x.content).hexdigest()!=r['sha256']:raise ValueError('archive changed, use saved snapshot for '+str(p))
   p.write_bytes(x.content)
  assert digest(p)==r['sha256']
