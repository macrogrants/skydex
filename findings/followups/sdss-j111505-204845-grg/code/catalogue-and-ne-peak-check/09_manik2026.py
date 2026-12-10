"""Cone-match against Table 1 (2333 GRGs from LoTSS-DR3) of Manik, Bhukta, Pal et al., arXiv:2611.13185v1 (submitted 2026-11-09),
parsed from the TeX source of the e-print (table1_grg_properties.tex). Not on VizieR as of 2026-12-10.
Usage: 09_manik2026.py <path-to-table1_grg_properties.tex>"""
import sys, re, json, csv, numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
HOST_RA, HOST_DEC = 168.77462075, 20.81253642  # parent finding (kept inline so the script runs with python -I)
rows = []
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    p = [x.strip() for x in line.rstrip().rstrip("\\").split("&")]
    if len(p) == 18 and re.fullmatch(r"\d+", p[0]) and re.match(r"J\d{6}[+-]\d{6}", p[1]):
        rows.append(p)
print("rows parsed:", len(rows), "(paper states 2333); first/last No.:", rows[0][0], rows[-1][0])
ra = np.array([float(r[2]) for r in rows]); de = np.array([float(r[3]) for r in rows])
c = SkyCoord(ra*u.deg, de*u.deg)
# internal sanity: source name must agree with RA/Dec columns
bad = 0
for r, cc in zip(rows, c):
    n = SkyCoord(r[1][1:3] + ":" + r[1][3:5] + ":" + r[1][5:7] + " " + r[1][7:10] + ":" + r[1][10:12] + ":" + r[1][12:14], unit=(u.hourangle, u.deg))
    if n.separation(cc).arcmin > 5: bad += 1
print("rows whose name and coordinates disagree by > 5':", bad)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]
out = {"n_rows": len(rows), "name_coord_mismatch_gt5arcmin": bad}
for nm, c0 in [("host", host), ("NE_peak", SkyCoord(pk["NE"]["ra"]*u.deg, pk["NE"]["dec"]*u.deg)), ("SW_peak", SkyCoord(pk["SW"]["ra"]*u.deg, pk["SW"]["dec"]*u.deg))]:
    s = c.separation(c0).arcmin; k = np.argsort(s)[:3]
    out[nm] = [{"sep_arcmin": round(float(s[j]), 2), "row": " & ".join(rows[j][:9])} for j in k]
    print(nm, out[nm])
# validation of the matcher with members of the same table: 3C 236-like check = recover row 1 and a row nearest RA 168
for j in (0, int(np.argmin(np.abs(ra - 168.8)))):
    s = c.separation(c[j]).arcmin; print("self-recovery row", rows[j][0], rows[j][1], "-> n within 5':", int((s < 5).sum()))
known = {"3C 236": SkyCoord(151.5071*u.deg, 34.9029*u.deg), "Alcyoneus": SkyCoord(123.59033*u.deg, 52.40278*u.deg)}
for nm, c0 in known.items():
    s = c.separation(c0).arcmin; j = int(np.argmin(s)); out["known_" + nm] = {"nearest_arcmin": round(float(s[j]), 2), "row": " & ".join(rows[j][:9])}; print(nm, out["known_" + nm])
# rows within 2 deg of the host, for the record
s = c.separation(host).deg
with open("tables/manik2026_within_2deg.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["No", "Source", "RA_deg", "Dec_deg", "z_best", "sigma_z", "z_ref", "LAS_arcmin", "D_kpc", "sep_host_arcmin"])
    for j in np.argsort(s):
        if s[j] < 2: w.writerow(rows[j][:9] + [round(float(s[j]*60), 2)])
json.dump(out, open("tables/manik2026_match.json", "w"), indent=1)
print("z range", min(float(r[4]) for r in rows), max(float(r[4]) for r in rows), "LAS min", min(float(r[7]) for r in rows), "D min", min(float(r[8]) for r in rows))
