from pathlib import Path
import hashlib,json,urllib.request
for name,rec in json.load(open('data-receipts.json')).items():
 p=Path(name)
 if not p.exists():
  with urllib.request.urlopen(rec['url'],timeout=60) as response:p.write_bytes(response.read())
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 if h!=rec['sha256']:raise RuntimeError(f'Archive checksum changed: {name}, expected {rec["sha256"]}, got {h}')
 print(name,h)
