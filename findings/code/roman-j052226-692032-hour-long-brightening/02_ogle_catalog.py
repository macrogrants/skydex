#!/usr/bin/env python
"""Step 2: fetch the OGLE Collection of Variable Stars (OCVS) LMC tables (ident + parameter
files) from the public OGLE archive and build one table of known variables in/near the
Roman field.  Output: work/lmc/ext/ogle_lmc_field.csv   (read-only public downloads)."""
import os, sys, re, datetime
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
from common import *

BASE = "https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/"
OUT = os.path.join(WORK, "ext", "ogle")
FILES = {"rrlyr": ["ident.dat", "RRab.dat", "RRc.dat", "RRd.dat", "aRRd.dat"],
         "dsct": ["ident.dat", "dsct.dat"], "ecl": ["ident.dat", "ecl.dat", "ell.dat"],
         "cep": ["ident.dat", "cepF.dat", "cep1O.dat"], "acep": ["ident.dat", "acepF.dat", "acep1O.dat"],
         "t2cep": ["ident.dat", "t2cep.dat"], "hb": ["ident.dat", "hb.dat"]}


def fetch():
    os.makedirs(OUT, exist_ok=True)
    for d, fl in FILES.items():
        for f in fl:
            dest = os.path.join(OUT, f"{d}_{f}")
            if os.path.exists(dest) and os.path.getsize(dest) > 0: continue
            r = requests.get(BASE + f"{d}/{f}", timeout=300, headers={"User-Agent": "python-requests"}); r.raise_for_status()
            open(dest, "wb").write(r.content)
    stamp = os.path.join(OUT, "download_date.txt")
    if not os.path.exists(stamp):
        open(stamp, "w").write(datetime.datetime.utcnow().isoformat() + "Z\n")


def sex2deg(ra, dec):
    h, m, s = [float(x) for x in ra.split(":")]
    sg = -1 if dec.strip().startswith("-") else 1
    d, mm, ss = [float(x) for x in dec.strip().lstrip("+-").split(":")]
    return 15 * (h + m / 60 + s / 3600), sg * (d + mm / 60 + ss / 3600)


def ident(d):
    rows = []
    for line in open(os.path.join(OUT, f"{d}_ident.dat")):
        m = re.match(r"(\S+)\s+(\S+)?\s+(\d\d:\d\d:\d\d\.\d+)\s+([+-]\d\d:\d\d:\d\d\.\d+)", line)
        if not m:
            m2 = re.match(r"(\S+)\s+(\d\d:\d\d:\d\d\.\d+)\s+([+-]\d\d:\d\d:\d\d\.\d+)", line)
            if not m2: continue
            oid, sub, ra, dec = m2.group(1), "", m2.group(2), m2.group(3)
        else:
            oid, sub, ra, dec = m.group(1), m.group(2) or "", m.group(3), m.group(4)
        r, de = sex2deg(ra, dec)
        rows.append((oid, d, sub, r, de))
    return pd.DataFrame(rows, columns=["ogle_id", "cls", "subtype", "ra", "dec"])


def params(d, f, pcol=3, acol=None, icol=1):
    """id -> (I mag, period, amplitude).  Columns are whitespace separated."""
    out = {}
    for line in open(os.path.join(OUT, f"{d}_{f}")):
        p = line.split()
        if len(p) <= pcol: continue
        def fl(x):
            try: return float(x)
            except Exception: return np.nan
        out[p[0]] = (fl(p[icol]), fl(p[pcol]), fl(p[acol]) if acol is not None and len(p) > acol else np.nan)
    return out


if __name__ == "__main__":
    fetch()
    tabs = []
    spec = {"rrlyr": [("RRab.dat", 3, 6), ("RRc.dat", 3, 6), ("RRd.dat", 3, 6), ("aRRd.dat", 3, 6)],
            "dsct": [("dsct.dat", 3, 6)], "ecl": [("ecl.dat", 3, 5), ("ell.dat", 3, 5)],
            "cep": [("cepF.dat", 3, 6), ("cep1O.dat", 3, 6)], "acep": [("acepF.dat", 3, 6), ("acep1O.dat", 3, 6)],
            "t2cep": [("t2cep.dat", 3, 6)], "hb": [("hb.dat", 3, None)]}
    for d in FILES:
        idt = ident(d)
        P = {}
        for f, pc, ac in spec[d]:
            P.update(params(d, f, pc, ac))
        idt["Imag"] = [P.get(i, (np.nan,) * 3)[0] for i in idt.ogle_id]
        idt["period"] = [P.get(i, (np.nan,) * 3)[1] for i in idt.ogle_id]
        idt["amp_I"] = [P.get(i, (np.nan,) * 3)[2] for i in idt.ogle_id]
        tabs.append(idt)
        print(d, len(idt), "with period", int(np.isfinite(idt.period).sum()))
    allv = pd.concat([t for t in tabs if len(t)], ignore_index=True)
    # field cut: generous box (1.5 deg half-width on the sky) around the WFI pointing; the
    # exact footprint is applied later by matching to the Roman reference star lists
    m = (np.abs(allv.dec + 69.5) < 1.5) & (np.abs((allv.ra - 80.5) * np.cos(np.radians(69.5))) < 1.5)
    fld = allv[m].reset_index(drop=True)
    fld.to_csv(os.path.join(WORK, "ext", "ogle_lmc_field.csv"), index=False)
    print("in field box:", len(fld)); print(fld.groupby(["cls"]).size())
