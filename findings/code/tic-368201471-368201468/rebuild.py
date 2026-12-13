from pathlib import Path
import hashlib,json,os,requests,subprocess,sys
home=Path(__file__).resolve().parent
os.chdir(home)
work=home/'run'
work.mkdir(exist_ok=True)
for name,rec in json.loads(Path('inputs.json').read_text()).items():
 p=work/name
 data=p.read_bytes() if p.exists() else requests.get(rec['url'],timeout=180).content
 if hashlib.sha256(data).hexdigest()!=rec['sha256']:
  raise ValueError(name+' changed or unavailable. Use the archived copy.')
 if not p.exists():p.write_bytes(data)
for code in ['photometry.py','pixels.py']:
 subprocess.run([sys.executable,str(home/code)],cwd=work,check=True)
