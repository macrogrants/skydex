"""Fetch public SPHEREx FITS cutouts using the frozen manifest or check the reduced input pack."""
from pathlib import Path
import requests,pandas as pd,hashlib
from concurrent.futures import ThreadPoolExecutor
def get(r):
    f=Path(r.file)
    if not f.exists():
        f.parent.mkdir(parents=True,exist_ok=True)
        z=requests.get(r.url,timeout=120)
        z.raise_for_status()
        if not z.content.startswith(b'SIMPLE'):raise ValueError('Unrecognized FITS response for '+r.file)
        f.write_bytes(z.content)
    sha=hashlib.sha256(f.read_bytes()).hexdigest()
    if sha not in (r.original_sha256,r.slim_sha256):raise ValueError('Unrecognized hash for '+r.file)
if __name__=='__main__':
    m=pd.read_csv('manifest.csv').merge(pd.read_csv('checksums.csv'),validate='1:1')
    assert len(m)==360
    with ThreadPoolExecutor(3) as ex:list(ex.map(get,m.itertuples()))
    print('All 360 image inputs checked')
