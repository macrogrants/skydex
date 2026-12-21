"""Optional download of ZTF science cutouts. Run in this directory."""
import csv,time,requests
from pathlib import Path
from astropy.io import fits
Path('data').mkdir(exist_ok=True)
with open('urls.csv') as f:
 for row in csv.DictReader(f):
    dest=Path('data')/row['file']
    if dest.exists(): continue
    res=requests.get(row['url'],timeout=90)
    res.raise_for_status()
    fits.HDUList.fromstring(res.content).close()
    dest.write_bytes(res.content)
    time.sleep(1)
