"""Download public astronomy files by original filename. Run in this folder."""
from pathlib import Path
from urllib.parse import urlparse
import csv,requests,hashlib
for item in csv.DictReader(open("more.csv")):
    fn=item["file"]
    if fn not in ("uk11b.csv","ps1.csv","vhs.tsv") and not fn.endswith((".fits",".fz")):continue
    if not Path(fn).name==fn:raise ValueError(fn)
    u=item["url"]
    if urlparse(u).scheme!="https" or urlparse(u).hostname not in {"dataportal.eso.org","alasky.cds.unistra.fr","vizier.cfa.harvard.edu","datalab.noirlab.edu","catalogs.mast.stsci.edu"}:raise ValueError(u)
    if Path(fn).exists():continue
    r=requests.get(u,timeout=180)
    r.raise_for_status()
    if hashlib.sha256(r.content).hexdigest()!=item["sha256"]:
        print("Newly generated metadata or changed data. Inspect before using",fn)
        Path(fn+".check").write_bytes(r.content)
    else:Path(fn).write_bytes(r.content)
