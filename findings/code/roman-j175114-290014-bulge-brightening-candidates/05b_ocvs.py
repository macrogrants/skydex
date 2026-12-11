"""Known-variable list for the whole mosaic from the OGLE Collection of Variable Stars (bulge), fetched from the OGLE
web server (VizieR box queries for VSX were timing out on 2026-12-11: CfA mirror HTTP 504, CDS 404).
Each class: ident.dat (ID, RA, Dec) plus the parameter file with I-band mean magnitude, period, amplitude where present.
Also merges the earlier agent's VSX and VIVACE tables for the six GBTDS fields (work/bulge/ext).
Output: work/bulge2/ext/ogle/<class>_ident.dat ..., work/bulge2/known_variables.csv"""
import os, sys, re, glob, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from astropy.coordinates import SkyCoord
import astropy.units as u
BASE = "https://www.astrouw.edu.pl/ogle/ogle4/OCVS/blg/"
B3 = "https://www.astrouw.edu.pl/ogle/ogle3/OIII-CVS/blg/"
D = os.path.join(EXT, "ogle"); os.makedirs(D, exist_ok=True)
H = {"User-Agent": "astro-catalog-client/1.0"}
FILES = {"lpv": ["ident.dat", "Miras.dat"], "ecl": ["ident.dat", "ecl.dat", "ell.dat"], "rrlyr": ["ident.dat", "RRab.dat", "RRc.dat"], "cep": ["ident.dat", "cepF.dat", "cep1O.dat"],
         "t2cep": ["ident.dat", "t2cep.dat"], "dsct": ["ident.dat", "dsct.dat"], "hb": ["ident.dat"], "rot": ["ident.dat", "rot.dat"], "dpv": ["ident.dat"]}


def get(url, dest):
    if os.path.exists(dest):
        return True
    try:
        r = requests.get(url, headers=H, timeout=600)
        if r.status_code != 200:
            print("  HTTP", r.status_code, url); return False
        open(dest, "wb").write(r.content); return True
    except Exception as e:
        print("  FAILED", url, repr(e)[:100]); return False


rows = []
for cls, files in FILES.items():
    for f in files:
        get(BASE + cls + "/" + f, os.path.join(D, f"{cls}_{f}"))
get(B3 + "lpv/ident.dat", os.path.join(D, "o3lpv_ident.dat"))
for p in sorted(glob.glob(os.path.join(D, "*_ident.dat"))):
    cls = os.path.basename(p).split("_")[0]; n = 0
    par = {}
    for q in glob.glob(os.path.join(D, cls + "_*.dat")):
        if q.endswith("ident.dat"):
            continue
        for line in open(q, errors="ignore"):
            s = line.split()
            if len(s) >= 4 and s[0].startswith("OGLE"):
                par[s[0]] = s[1:]
    for line in open(p, errors="ignore"):
        m = re.search(r"(\d\d:\d\d:\d\d\.\d+)\s+([+-]\d\d:\d\d:\d\d\.\d+)", line)
        if not m or not line.startswith("OGLE"):
            continue
        s = line.split(); sub = s[1] if len(s) > 1 and not re.match(r"\d\d:", s[1]) else ""
        rows.append((s[0], cls, sub, m.group(1), m.group(2), " ".join(par.get(s[0], [])[:6]))); n += 1
    print(cls, n, "rows; parameter rows", len(par))
T = pd.DataFrame(rows, columns=["name", "cls", "sub", "ras", "decs", "par"])
c = SkyCoord(T.ras.values, T.decs.values, unit=(u.hourangle, u.deg)); T["ra"] = c.ra.deg; T["dec"] = c.dec.deg
T = T[(T.ra > 264.5) & (T.ra < 269.4) & (T.dec > -31.3) & (T.dec < -27.0)].drop(columns=["ras", "decs"])
T["src"] = "OGLE-OCVS"
# earlier agent's VSX / VIVACE tables for the six GBTDS fields
import importlib.util
ext_old = os.path.join(OLD, "ext"); extra = []
for f in sorted(glob.glob(os.path.join(ext_old, "vsx_f?.tsv"))):
    L = [l for l in open(f, errors="ignore") if l.strip() and not l.startswith("#")]
    hdr = L[0].rstrip("\n").split("\t")
    for l in L[3:]:
        v = dict(zip(hdr, [x.strip() for x in l.rstrip("\n").split("\t")]))
        try:
            c1 = SkyCoord(v["RAJ2000"], v["DEJ2000"], unit=(u.hourangle, u.deg)) if ":" in v["RAJ2000"] or " " in v["RAJ2000"].strip() else None
            ra, dec = (c1.ra.deg, c1.dec.deg) if c1 is not None else (float(v["RAJ2000"]), float(v["DEJ2000"]))
            extra.append((v.get("Name", ""), v.get("Type", ""), "", ra, dec, f"max={v.get('max','')} min={v.get('min','')} P={v.get('Period','')}", "VSX"))
        except Exception:
            pass
for f in sorted(glob.glob(os.path.join(ext_old, "vivace_f?.tsv"))):
    L = [l for l in open(f, errors="ignore") if l.strip() and not l.startswith("#")]
    hdr = L[0].rstrip("\n").split("\t")
    for l in L[3:]:
        v = dict(zip(hdr, [x.strip() for x in l.rstrip("\n").split("\t")]))
        try:
            extra.append(("VIVACE " + v["VIVACE"], v["Class"], "", float(v["RA_ICRS"]), float(v["DE_ICRS"]), f"P={v['Period']} prob={v['Prob']}", "VIVACE"))
        except Exception:
            pass
E = pd.DataFrame(extra, columns=["name", "cls", "sub", "ra", "dec", "par", "src"]).drop_duplicates(["name"])
print("VSX rows", (E.src == "VSX").sum(), "VIVACE rows", (E.src == "VIVACE").sum(), "(six GBTDS fields only)")
A = pd.concat([T, E], ignore_index=True)
A.to_csv(os.path.join(WORK, "known_variables.csv"), index=False)
print(A.groupby(["src", "cls"]).size().sort_values(ascending=False).head(40).to_string())
