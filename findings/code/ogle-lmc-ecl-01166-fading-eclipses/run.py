"""Run from a writable directory. Uses the public OGLE and MAST archives."""
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile
import requests

root = Path(__file__).resolve().parent
base = "https://www.astrouw.edu.pl/ogle/"
old = base + "ogle3/OIII-CVS/lmc/"
new = base + "ogle4/OCVS/lmc/ecl/phot/"
star = "OGLE-LMC-ECL-01166"
def fetch(name, url, params=None):
    path = Path(name)
    if not path.exists():
        response = requests.get(url, params=params, timeout=180)
        response.raise_for_status()
        if name.endswith(".zip") and not response.content.startswith(b"PK"):
            raise ValueError(name)
        path.write_bytes(response.content)

for band in "IV":
    fetch("IIIOGLE-LMC-ECL-01166.dat" if band == "I" else "iiiV.dat",
          old + f"ecl/phot/{band}/{star}.dat")
    fetch(f"lpv{band}.dat", old + f"lpv/phot/{band}/OGLE-LMC-LPV-03766.dat")
    fetch(star + band + ".dat", new + f"{band}/{star}.dat")
for row in (root / "hashes.txt").read_text().splitlines():
    digest, name = row.split()
    if hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise ValueError("Check archive version for " + name)
def run(script):
    subprocess.run([sys.executable, str(root / script)], check=True)
run("pairs.py")
run("plot.py")
Path("events").mkdir(exist_ok=True)
for name, ra, dec in [("target",72.33329167,-69.26802778),("match",71.95883333,-69.37938889)]:
    for sector in [*range(27,40),61,*range(63,70),*range(87,91),*range(93,99)]:
        file = f"{name}{sector}.zip"
        fetch(file, "https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
              dict(ra=ra,dec=dec,x=9,y=9,units="px",sector=sector))
        if not zipfile.is_zipfile(file):
            raise ValueError(file)
run("tess.py")
run("chart.py")
