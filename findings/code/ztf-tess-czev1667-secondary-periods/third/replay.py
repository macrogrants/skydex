from pathlib import Path
import subprocess,sys,os,hashlib,json,requests
R=Path(__file__).resolve().parent
env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
for name,m in json.loads((R/'manifest.json').read_text()).items():
 p=R.parent/name
 if not p.exists():
  if '--fetch' not in sys.argv:raise FileNotFoundError(p)
  r=requests.get(m['url'],timeout=180);r.raise_for_status()
  if hashlib.sha256(r.content).hexdigest()!=m['sha256']:raise ValueError('Archive response changed. Use the preserved snapshot for '+name)
  p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(r.content)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=m['sha256']:raise ValueError(name)
for name in ['test','dr4','robust4','ps','sky','sub','comb','new','sensitivity','plot3']:
 with open(R/(name+'.txt'),'w',encoding='utf8') as out:
  subprocess.run([sys.executable,name+'.py'],cwd=R,env=env,check=True,stdout=out)
 print(name,'OK',flush=True)
