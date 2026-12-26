"""Download public science inputs at fixed URLs, verify byte hashes, rerun analyses.

Run python reproduce_followup.py from this folder. The original downloaded bytes are
expected; if a public server regenerates a FITS cutout, inspect the change before
using it rather than ignoring the mismatch. No credentials or paid data needed.
"""
from pathlib import Path
import csv, hashlib, subprocess, sys, urllib.request
ROOT=Path(__file__).resolve().parent
files={'ls-dr10.fits','des-dr1.fits','687877-S9.fits.gz','687877-S9-dq.fits.gz','697936-S27.fits.gz','697936-S27-dq.fits.gz','797090-N8.fits.gz','797090-N8-dq.fits.gz'}
def fetch(path,url,expected):
    if not path.exists():
        with urllib.request.urlopen(url, timeout=90) as source, path.open('wb') as out:
            while chunk:=source.read(1024*1024): out.write(chunk)
    actual=hashlib.sha256(path.read_bytes()).hexdigest()
    if actual!=expected: raise RuntimeError(f'{path.name}: source SHA256 changed ({actual})')
with (ROOT/'sources.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['filename'] in files: fetch(ROOT/r['filename'],r['url'],r['sha256'])
base='https://api.skymapper.nci.org.au/public/siap/dr4/get_image?image=20180714164546-27&format={fmt}&pos=12.113283,-59.124091&size=0.09,0.09'
for fn,fmt,sha in [('skymapper-main.fits','fits','992d28d96b405d49fdb0c938615167a97285a73f6f8525058bad41ee33ac2fe6'),('skymapper-mask.fits','mask','9c06008f280b716a2d0bd7aceeeae11b213db3a3ec1162d7d49b47225bc1236a')]:
    fetch(ROOT/'novelty'/fn,base.format(fmt=fmt),sha)
for d,names in [(ROOT,['coadd_check.py','split_check.py','split_mask45.py']),(ROOT/'novelty',['blank_overlap.py','skymapper_check.py'])]:
    for name in names: subprocess.run([sys.executable,name],cwd=d,check=True)
