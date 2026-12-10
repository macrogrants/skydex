"""Minimal TAP sync helper with table upload (generic User-Agent)."""
import requests, io, time
from astropy.table import Table
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZ = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
SIMBAD = ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
def tap(url, q, upload=None, maxrec=2000000, tries=3, timeout=120):
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q, "MAXREC": str(maxrec)}
    files = None
    if upload is not None:
        name, tab = upload
        b = io.BytesIO(); tab.write(b, format="votable"); b.seek(0)
        data["UPLOAD"] = f"{name},param:{name}"; files = {name: (name + ".xml", b.getvalue())}
    err = None
    for i in range(tries):
        try:
            r = requests.post(url, data=data, files=files, headers=UA, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return Table.read(r.text, format="ascii.csv") if r.text.strip() else Table()
            err = f"HTTP {r.status_code}: {r.text[:300]}"
        except Exception as e:
            err = repr(e)[:300]
        time.sleep(5 * (i + 1))
    raise RuntimeError(err)
