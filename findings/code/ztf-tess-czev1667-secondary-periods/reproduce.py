from pathlib import Path
import hashlib,json,io,zipfile,requests,sys,subprocess
import numpy as np
from modes import data,fit,pd
from pixels import run
def digest(b):return hashlib.sha256(b).hexdigest()
def payload(name,b):
 if name.endswith('.zip'):
  with zipfile.ZipFile(io.BytesIO(b)) as z:return z.read(z.namelist()[0])
 return b
root=Path(__file__).resolve().parent
import os
os.chdir(root)
for name,r in json.loads(Path('inputs.json').read_text()).items():
 p=Path(name);p.parent.mkdir(exist_ok=True)
 if not p.exists():
  if '--offline' in sys.argv:raise FileNotFoundError(p)
  res=requests.get(r['url'],timeout=180);res.raise_for_status()
  if digest(payload(name,res.content))!=r['payload_sha256']:raise ValueError('Changed observation '+name)
  p.write_bytes(res.content)
 assert digest(payload(name,p.read_bytes()))==r['payload_sha256'],name
for folder,ident,f,g,a,d in [('fifth','054829',10.395207776641382,12.925144925411754,87.12292,29.79228),('ds','040137',10.235967370625051,10.182142407476512,60.40522,58.47299)]:
 z=pd.read_csv(next(Path('ds').glob('*'+ident+'*csv')))
 for band in ['zr','zg']:
  t,y=data(z,band);print(ident,band,len(t),fit(t,y,f,g)[1:])
 for path in sorted(Path(folder).glob('*.zip')):
  row=run(path,f,g,a,d);print(*row,'ratio',row[5]/row[4],'jack sn',row[5]/row[11])
  if path.name=='hold72.zip':
   assert row[1]==9045 and abs(row[8]+.18566)<.15 and row[9]==row[10] and .10<row[5]/row[4]<.21 and row[5]/row[11]>5
for script in ['joint.py','spatial.py','lead_plot.py','plot.py']:
 subprocess.run([sys.executable,script],check=True)
if '--search' in sys.argv:
 for script in ['modes.py','robust.py','fifth_robust.py','verify.py','audits.py']:subprocess.run([sys.executable,script],check=True)
