from pathlib import Path
from urllib.request import urlretrieve
import hashlib
for url in Path('manifest.txt').read_text().splitlines():
 p=Path(url.split('/')[-1]);print(p,flush=True)
 if not p.exists():
  tmp=p.with_suffix('.part');urlretrieve(url,tmp);tmp.rename(p)
for line in Path('inputs.sha256').read_text().splitlines():
 h,name=line.split();assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,name
