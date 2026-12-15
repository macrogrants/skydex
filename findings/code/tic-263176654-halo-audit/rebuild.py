"""Rebuild the stellar-companion tests from pinned public files in a dedicated work directory."""
import csv, hashlib, os, subprocess, sys
from pathlib import Path
import requests
HERE=Path(__file__).resolve().parent
def check(path,expected):
 with path.open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=expected:raise ValueError(f'Input hash mismatch: {path}')
def gaia():
 for row in csv.DictReader((HERE/'gaia.csv').open()):
  dest=Path(row['file'])
  if dest.name!=str(dest) or dest.suffix!='.parquet' or not row['url'].startswith('https://gaia-dr4.eu-1.cdn77-storage.com/Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/data/'):raise ValueError(dest)
  if not dest.exists():
   with requests.get(row['url'],stream=True,timeout=180) as r:
    r.raise_for_status()
    tmp=dest.with_suffix('.part')
    with tmp.open('wb') as f:
     for b in r.iter_content(1048576):f.write(b)
    check(tmp,row['sha256'])
    tmp.replace(dest)
  check(dest,row['sha256'])
if __name__=='__main__':
 os.chdir(HERE)
 gaia()
 for script in ('field.py','velocities.py','eccentric.py','tess/run.py'):
  p=HERE/script
  subprocess.run([sys.executable,str(p)],cwd=p.parent,check=True)
 subprocess.run([sys.executable,'plot.py'],check=True)
