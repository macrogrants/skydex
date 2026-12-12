"""DOLPHOT combined photometry near a target. Usage: dolphot_near.py phot columns ref.fits ra dec rad nimg [nblists.json]"""
import sys, json, re, numpy as np, warnings; warnings.filterwarnings("ignore")
from astropy.io import fits; from astropy.wcs import WCS
ph, colf, ref, RA, DEC, R, nimg = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
cols = [l.strip().split(". ", 1)[1] for l in open(colf)]
d = np.loadtxt(ph, ndmin=2); w = WCS(fits.getheader(ref))
filts = []
for c in cols:
    m = re.match(r"Instrumental VEGAMAG magnitude, (\S+)$", c)
    if m: filts.append(m.group(1))
ci = lambda name: cols.index(name)
AB = {"ACS_F606W": 0.087, "ACS_F814W": 0.424, "WFC3_F110W": 0.752, "WFC3_F160W": 1.246}  # approx AB-Vega
ra, de = w.pixel_to_world_values(d[:, 2]-0.5, d[:, 3]-0.5)
cosd = np.cos(np.radians(DEC))
if len(sys.argv) > 8:  # astrometric check vs photutils list on same ref frame family
    L = json.load(open(sys.argv[8]))["lists"]; k = [k for k in L if k.startswith("HST")][0]
    A = np.array([[q["ra"], q["dec"]] for q in L[k] if q["snr"] > 20]); off = []
    for a in A:
        dd = np.hypot((ra-a[0])*cosd, de-a[1])*3600; j = dd.argmin()
        if dd[j] < 0.15: off.append(((ra[j]-a[0])*cosd*3600, (de[j]-a[1])*3600))
    off = np.array(off); print(f"astrometric check vs {k}: n={len(off)} median dRA={np.median(off[:,0])*1000:.1f} mas dDec={np.median(off[:,1])*1000:.1f} mas")
dra = (ra-RA)*cosd*3600; dde = (de-DEC)*3600; sep = np.hypot(dra, dde)
# per-image usable count: per-image flag column (13 cols per image after the per-filter blocks)
pi = [i for i, c in enumerate(cols) if c.startswith("Photometry quality flag, ") and "(" in c]
pm = [i for i, c in enumerate(cols) if c.startswith("Instrumental VEGAMAG magnitude, ") and "(" in c]
idx = np.where(sep < R)[0]; idx = idx[np.argsort(sep[idx])]
rows = []
for j in idx:
    r = dict(ra=round(float(ra[j]), 7), dec=round(float(de[j]), 7), sep=round(float(sep[j]), 3), dRA=round(float(dra[j]), 3), dDec=round(float(dde[j]), 3),
             x_ref=round(float(d[j, 2]), 2), y_ref=round(float(d[j, 3]), 2), type=int(d[j, 10]), snr=round(float(d[j, 5]), 1), sharp=round(float(d[j, 6]), 3), round=round(float(d[j, 7]), 3), crowd=round(float(d[j, 9]), 3),
             n_img_ok=int(sum((d[j, a] <= 2) and (d[j, b] < 90) for a, b in zip(pi, pm))), n_img=nimg)
    for f in filts:
        m = d[j, ci(f"Instrumental VEGAMAG magnitude, {f}")]
        r[f+"_AB"] = round(float(m + AB.get(f, 0)), 3) if m < 90 else None
        r[f+"_err"] = round(float(d[j, ci(f"Magnitude uncertainty, {f}")]), 3); r[f+"_snr"] = round(float(d[j, ci(f"Signal-to-noise, {f}")]), 1)
        r[f+"_sharp"] = round(float(d[j, ci(f"Sharpness, {f}")]), 3); r[f+"_crowd"] = round(float(d[j, ci(f"Crowding, {f}")]), 3); r[f+"_flag"] = int(d[j, ci(f"Photometry quality flag, {f}")])
    rows.append(r)
print(f"{len(rows)} DOLPHOT sources within {R}\"")
import os; out = os.path.splitext(sys.argv[1])[0] + "_near"
import csv
with open(out + ".csv", "w") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
for r in rows:
    if r["sep"] < 1.5: print({k: v for k, v in r.items() if k not in ("x_ref", "y_ref")})
print("csv:", out + ".csv")
