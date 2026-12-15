"""Fetch the fixed public input list and reproduce this TESS audit in the current folder."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
import requests

def retrieve(row):
    p = Path(row["path"])
    url = row["locator"]
    hosts = {"mast.stsci.edu", "gea.esac.esa.int", "exoplanetarchive.ipac.caltech.edu"}
    if str(p) != p.name or p.suffix not in {".fits", ".zip", ".csv"} or urlparse(url).hostname not in hosts or not url.startswith("https://"):
        raise ValueError(row)
    if not p.exists():
        response = requests.get(url, timeout=150)
        response.raise_for_status()
        data = response.content
        magic = {".fits": b"SIMPLE", ".zip": b"PK", ".csv": b""}[p.suffix]
        if not data.startswith(magic) or b"<html" in data[:300].lower():
            raise ValueError(f"Unexpected response for {p}")
        p.write_bytes(data)
    if hashlib.sha256(p.read_bytes()).hexdigest() != row["sha256"]:
        print(f"WARNING: changed archive bytes for {p}. Check source revisions and generated metadata.")

if __name__ == "__main__":
    with open("inputs.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 25:
        raise ValueError("Incomplete manifest")
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(retrieve, rows))
    for pattern in ("*.fits", "s[0-9]*.zip"):
        if {p.name for p in Path().glob(pattern)} != {r["path"] for r in rows if Path(r["path"]).match(pattern)}:
            raise ValueError("Use a dedicated directory with only the listed FITS and cutouts")
    for script in ("measure.py", "pixels.py", "timing.py"):
        subprocess.run([sys.executable, script], check=True)
