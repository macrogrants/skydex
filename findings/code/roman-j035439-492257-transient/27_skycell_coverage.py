"""Which Roman L3 sky cells contain a position, and which programs/visits/filters have products on those cells.
Method: (1) list the distinct sky-cell names of the given reference program from a pre-extracted subset of data/index/keys.tsv;
(2) fetch asn.json files of that program to get skycell_wcs_info (tangent projection: projection centre, pixel scale, x0/y0, nx/ny);
the cell index -> x0,y0 relation is linear, fitted from a few cells and then verified on the predicted cell(s);
(3) list every key in keys.tsv (all programs) whose name contains one of the cell ids that contain the position.
usage: 27_skycell_coverage.py <ra> <dec> <ref_prog> <keys_subset.tsv> <out_prefix>"""
import sys, re, json, itertools, numpy as np, pandas as pd, requests
ra, dec, prog, subset, outp = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
keys = [l.split("\t")[0] for l in open(subset)]
pat = re.compile(r"_(\d{3}[mp]\d{2})x(\d+)y(\d+)_")
cells = {}
for k in keys:
    m = pat.search(k)
    if m and "/%s/L3/" % prog in k and k.endswith("_asn.json"): cells.setdefault((m.group(1), int(m.group(2)), int(m.group(3))), k)
print("reference program %s: %d distinct sky cells in projection regions %s" % (prog, len(cells), sorted({c[0] for c in cells})))
def info(key): return requests.get(B + key, headers=UA, timeout=60).json()["skycell_wcs_info"]
# every cell of the reference program is tested with its OWN geometry (centre, size, orientation), no index arithmetic:
# offset of the position from the cell centre in the local tangent plane, rotated by 'orientat' into the cell frame.
# (a first version extrapolated cell indices linearly from two cells; that was wrong and is not used)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as pool: W = dict(zip(cells, pool.map(info, [cells[c] for c in cells])))
found = []; geo = []
for c, w in W.items():
    a0, d0 = np.radians(w["ra_center"]), np.radians(w["dec_center"]); a, d = np.radians(ra), np.radians(dec)
    cc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    if cc < 0.99: continue
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / cc) * 3600; eta = np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / cc) * 3600
    half = 0.5 * w["nx"] * w["pixel_scale"] * 3600; worst = 1e9
    for sgn in (1, -1):                       # the sign convention of 'orientat' is not assumed: both are tried, the worse case is kept
        t = np.radians(sgn * w["orientat"]); u = xi * np.cos(t) - eta * np.sin(t); v = xi * np.sin(t) + eta * np.cos(t); worst = min(worst, half - max(abs(u), abs(v)))
    name = "%sx%02dy%02d" % c
    if worst > -10:                           # inside, or within 10 arcsec outside the nominal edge (kept, flagged)
        found.append(name); geo.append(dict(cell=name, ra_center=w["ra_center"], dec_center=w["dec_center"], half_size_arcsec=round(half, 1), dE_arcsec=round(xi, 1), dN_arcsec=round(eta, 1), margin_inside_arcsec=round(worst, 1)))
print(pd.DataFrame(geo).to_string(index=False)); pd.DataFrame(geo).to_csv(outp + "_cells.csv", index=False)
print("cells containing the position:", found)
rows = []
for k in keys:
    for c in found:
        if "_" + c + "_" in k:
            p = k.split("/"); m = re.search(r"_v(\d+)_", k); f = re.search(r"_(f\d{3}|grism|prism)_", k)
            rows.append(dict(cell=c, program=p[2], level=p[3], visit=m.group(1) if m else "", filt=f.group(1) if f else "", key=k))
o = pd.DataFrame(rows); o.to_csv(outp + "_keys.csv", index=False)
if len(o):
    s = o[o.key.str.endswith("_asn.json")].groupby(["program", "visit", "filt"]).cell.apply(lambda v: ",".join(sorted(set(v)))).reset_index(); s.to_csv(outp + "_visits.csv", index=False)
    pd.set_option("display.width", 200); print(s.to_string(index=False)); print("programs with products on these cells:", sorted(o.program.unique()))
