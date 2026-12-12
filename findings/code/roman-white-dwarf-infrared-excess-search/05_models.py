"""Koester (2010) pure-hydrogen white-dwarf model spectra and filter curves from the Spanish Virtual Observatory (read-only).
-> work/wd/svo/koester/<teff>_<logg>.txt (ascii spectra, logg 7.0..9.0 step 0.5), work/wd/svo/filters/<name>.xml
usage: 05_models.py"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import re, time
H = {"User-Agent": "python-requests"}
idx = open(W + "/svo/koester_index.xml").read()
rows = re.findall(r"<TD>(\d+)</TD><TD>([\d.]+)</TD><TD>\d+</TD><TD>[^<]*</TD><TD>[\d.]+</TD><TD>[\d.]+</TD><TD>([\d.]+)</TD><TD>([\d.]+)</TD><TD><!\[CDATA\[([^\]]+)\]\]>", idx)
print("models in index", len(rows), "teff", sorted({int(r[0]) for r in rows})[:5], "...", max(int(r[0]) for r in rows), "logg", sorted({float(r[1]) for r in rows}))
os.makedirs(W + "/svo/koester", exist_ok=True); os.makedirs(W + "/svo/filters", exist_ok=True); n = 0
for t, g, w0, w1, url in rows:
    if float(g) not in (7.0, 7.5, 8.0, 8.5, 9.0): continue
    dest = W + "/svo/koester/%s_%s.txt" % (t, g)
    if os.path.exists(dest): continue
    for a in range(4):
        try:
            r = requests.get(url + "&format=ascii", headers=H, timeout=120); r.raise_for_status()
            if len(r.content) < 10000: raise IOError("short")
            open(dest, "wb").write(r.content); n += 1; break
        except Exception as ex:
            if a == 3: print("FAILED", t, g, ex, flush=True)
            time.sleep(3)
    time.sleep(0.2)
print("downloaded", n, "have", len(os.listdir(W + "/svo/koester")))
FL = ["Roman/WFI.F062", "Roman/WFI.F087", "Roman/WFI.F106", "Roman/WFI.F129", "Roman/WFI.F146", "Roman/WFI.F158", "Roman/WFI.F184", "Roman/WFI.F213",
      "GAIA/GAIA3.G", "GAIA/GAIA3.Gbp", "GAIA/GAIA3.Grp", "2MASS/2MASS.J", "2MASS/2MASS.H", "2MASS/2MASS.Ks", "Paranal/VISTA.Y", "Paranal/VISTA.J", "Paranal/VISTA.H", "Paranal/VISTA.Ks",
      "PAN-STARRS/PS1.g", "PAN-STARRS/PS1.r", "PAN-STARRS/PS1.i", "PAN-STARRS/PS1.z", "PAN-STARRS/PS1.y", "WISE/WISE.W1", "WISE/WISE.W2", "UKIRT/UKIDSS.Y", "UKIRT/UKIDSS.J", "UKIRT/UKIDSS.H", "UKIRT/UKIDSS.K"]
for f in FL:
    dest = W + "/svo/filters/" + f.replace("/", "_") + ".xml"
    if os.path.exists(dest): continue
    r = requests.get("https://svo2.cab.inta-csic.es/theory/fps/fps.php", params={"ID": f}, headers=H, timeout=120); r.raise_for_status(); open(dest, "wb").write(r.content); print(f, len(r.content)); time.sleep(0.2)
