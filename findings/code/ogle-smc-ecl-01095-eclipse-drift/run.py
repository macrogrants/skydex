from pathlib import Path
import os,sys,subprocess,hashlib,json,requests
os.chdir(Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']='1'
for name,data in json.loads(Path('inputs.json').read_text()).items():
 p=Path(name)
 p.parent.mkdir(exist_ok=True)
 if not p.exists():
  r=requests.get(data['url'],timeout=150)
  r.raise_for_status()
  p.write_bytes(r.content)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=data['sha256']:
  print('Changed archive bytes, verify product before comparison:',name)
for s in ['clockfit.py','tess.py','audit.py','rival.py']:
 subprocess.run([sys.executable,s],check=True)

for script in ['direct','cadence','gaiafit','periodplot']:
 with open('extended/'+script+'.txt','w') as o:
  subprocess.run([sys.executable,script+'.py'],check=True,stdout=o)
