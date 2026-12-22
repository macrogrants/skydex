"""Optional live download or reuse an existing MAST file cache. No image analysis."""
from pathlib import Path
import csv, io, sys, hashlib, requests
from zipfile import ZipFile
import numpy as np
from astropy.io import fits
here=Path(__file__).resolve().parent
cache=Path(sys.argv[1]);cache.mkdir(exist_ok=True,parents=True)
def process(row):
    k=row['name']; path=cache/k
    if not path.exists():
        q=requests.get(row['url'],timeout=180)
        q.raise_for_status()
        path.write_bytes(q.content)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:
        print(k,'archive bytes differ. Compare the extracted rows before using them.')
    f=path
    if k.endswith('.zip'):
        with ZipFile(path) as z:
            f=io.BytesIO(z.read(next(n for n in z.namelist() if n.endswith('.fits'))))
    with fits.open(f) as hd:
        d=hd[1].data
        h=hd[0].header
        assert int(h.get('CAMERA',hd[1].header.get('CAMERA')))==2
        cols=['SAP_FLUX','SAP_BKG','SYS_RM_FLUX','DET_FLUX','PDCSAP_FLUX']
        t=d['TIME']
        mask=((t>2318.4)&(t<2320.28)) if k.startswith('s37') else (((t>4100.5)&(t<4101.33))|((t>4102.8)&(t<4103.36)))
        for j in np.flatnonzero(mask):
            out.writerow([k,float(t[j]),int(d['QUALITY'][j]),*[float(d[c][j]) if c in d.names else '' for c in cols]])
with (here/'mast.csv').open() as files, (here/'quality.csv').open('w',newline='') as op:
    out=csv.writer(op,lineterminator='\n')
    out.writerow(['product','btjd','quality','SAP_FLUX','SAP_BKG','SYS_RM_FLUX','DET_FLUX','PDCSAP_FLUX'])
    for r in csv.DictReader(files):process(r)
