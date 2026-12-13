from pathlib import Path
import os,sys,runpy,json,hashlib,requests
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
work=Path('tic252294108-data')
work.mkdir(exist_ok=True)
os.chdir(work)
for name,r in json.loads((base/'inputs.json').read_text()).items():
 p=Path(name)
 p.parent.mkdir(exist_ok=True)
 if not p.exists():
  res=requests.get(r['url'],timeout=180)
  res.raise_for_status()
  p.write_bytes(res.content)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
  raise ValueError('Archive bytes differ from original. Check release, FITS metadata and row coverage before reuse. '+name)
for f in ['mix125.py','pixel125.py','fold125.py']:runpy.run_path(str(base/f),run_name='__main__')

os.chdir('follow125')
for f in ['predict.py','shape.py','audit.py']:runpy.run_path(str(base/f),run_name='__main__')
