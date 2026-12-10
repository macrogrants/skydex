"""Cone-match against Table 1 of Lao et al. 2026, ApJS 286, 14 (doi:10.3847/1538-4365/ae96ae; arXiv:2608.08410): 5,595 giant radio source
candidates from TGSS ADR1. Machine-readable table from the journal. Usage: python -I 09b_lao2026.py <t1_mrt.txt>"""
import sys, json, csv, numpy as np
from astropy.io import ascii
from astropy.coordinates import SkyCoord
import astropy.units as u
HOST_RA, HOST_DEC = 168.77462075, 20.81253642   # parent finding (inline so the script runs with python -I)
t = ascii.read(sys.argv[1], format="mrt")
print("rows:", len(t), "(paper: 5,595)")
c = SkyCoord(np.array(t["RAdeg"], float)*u.deg, np.array(t["DEdeg"], float)*u.deg)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]
out = {"n_rows": len(t)}
for nm, c0 in [("host", host), ("NE_peak", SkyCoord(pk["NE"]["ra"]*u.deg, pk["NE"]["dec"]*u.deg)), ("SW_peak", SkyCoord(pk["SW"]["ra"]*u.deg, pk["SW"]["dec"]*u.deg))]:
    s = c.separation(c0).arcmin; k = np.argsort(s)[:3]
    out[nm] = [{"sep_arcmin": round(float(s[j]), 2), "row": " | ".join(str(t[j][x]) for x in ["Short", "FullName", "RAdeg", "DEdeg", "z", "f_z", "LAS", "LLS"])} for j in k]
    print(nm, out[nm])
for nm, c0 in {"3C 236": SkyCoord(151.5071*u.deg, 34.9029*u.deg), "Alcyoneus": SkyCoord(123.59033*u.deg, 52.40278*u.deg)}.items():
    s = c.separation(c0).arcmin; j = int(np.argmin(s)); out["known_" + nm] = {"nearest_arcmin": round(float(s[j]), 2), "row": " | ".join(str(t[j][x]) for x in ["Short", "f_Short", "FullName", "RAdeg", "DEdeg", "z", "LAS", "LLS"])}; print(nm, out["known_" + nm])
print("any Short starting J1115:", [str(x) for x in t["Short"] if str(x).startswith("J1115")])
json.dump(out, open("tables/lao2026_match.json", "w"), indent=1)
