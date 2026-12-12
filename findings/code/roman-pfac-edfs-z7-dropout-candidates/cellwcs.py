"""Sky <-> pixel for Roman L3 sky cells: gnomonic (TAN) projection about (ra_ref, dec_ref) with the tangent point at pixel (x_ref, y_ref),
scale pixel_scale_ref = 0.055 arcsec and axes x = -xi (east to the left), y = +eta, as given in the catalogue metadata
(roman.meta.wcsinfo: ra_ref, dec_ref, x_ref, y_ref, pixel_scale_ref, rotation_matrix [[-1,0],[0,1]]).  Checked against catalogue (ra, dec, x, y)
pairs in the module self-test.

The release holds TWO builds of the L3/L4 products of the same exposures:
  family "L": association code_version 1.2.0, sky-cell reference file roman_wfi_skycells_0002 (vparity -1): east to the left; used here
  family "R": association code_version 1.0.3, older sky-cell definition without the parity term: x = +xi (east to the RIGHT, a mirror image),
              and the cell called x<a>y<b> covers the footprint of family-L cell x<100-b>y<a>
Every (footprint, visit, filter) of family R also exists in family L (checked for 1049, 1084, 1062, 1089, 1020), so only family L is used:
using both would count every source and every square degree twice.  The family of a cell is decided from its own metadata: the cell centre
(wcsinfo.ra, wcsinfo.dec) must map to pixel (2499.5, 2499.5) with x = x_ref - xi (L) or x = x_ref + xi (R)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
PS = 0.055 / 3600.0
_m = {}; _all = {}
def cells(prog):
    if prog not in _m:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True)
        m = m.drop_duplicates("cell").set_index("cell")[["ra_ref", "dec_ref", "x_ref", "y_ref", "ra_c", "dec_c"]].astype(float)
        a0, d0 = np.radians(m.ra_ref), np.radians(m.dec_ref); a, d = np.radians(m.ra_c), np.radians(m.dec_c)
        cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0); xi = np.degrees(np.cos(d) * np.sin(a - a0) / cosc) / PS
        m["family"] = np.where(abs(m.x_ref - xi - 2499.5) < 3, "L", np.where(abs(m.x_ref + xi - 2499.5) < 3, "R", "?"))
        _all[prog] = m; _m[prog] = m[m.family == "L"]
    return _m[prog]
def family(prog):
    """dict cell -> 'L' / 'R' / '?' for every cell with a catalogue"""
    cells(prog); return _all[prog].family.to_dict()
def sky2pix(prog, cell, ra, dec):
    c = cells(prog).loc[cell]; a0, d0 = np.radians(c.ra_ref), np.radians(c.dec_ref); a, d = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    xi = np.cos(d) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / cosc
    return c.x_ref - np.degrees(xi) / PS, c.y_ref + np.degrees(eta) / PS
def pix2sky(prog, cell, x, y):
    c = cells(prog).loc[cell]; a0, d0 = np.radians(c.ra_ref), np.radians(c.dec_ref)
    xi = -np.radians((np.asarray(x, float) - c.x_ref) * PS); eta = np.radians((np.asarray(y, float) - c.y_ref) * PS)
    den = np.cos(d0) - eta * np.sin(d0); a = a0 + np.arctan2(xi, den); d = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(a - a0), den)
    return np.degrees(a) % 360, np.degrees(d)
def find_cell(prog, ra, dec):
    """cell whose unique area (100 <= x, y < 4900) holds the position, or None"""
    C = cells(prog); d2 = ((C.ra_c - ra) * np.cos(np.radians(dec))) ** 2 + (C.dec_c - dec) ** 2
    for cell in d2.nsmallest(6).index:
        x, y = sky2pix(prog, cell, ra, dec)
        if 100 <= x < 4900 and 100 <= y < 4900: return cell, float(x), float(y)
    return None
if __name__ == "__main__":
    import sys
    prog = sys.argv[1]; fm = family(prog); print(prog, "cells by family:", pd.Series(fm).value_counts().to_dict())
    M = pd.read_parquet(sorted(glob.glob("work/highz/master/%s_*.parquet" % prog))[0]); M = M[M.cell.map(fm) == "L"].sample(2000, random_state=1)
    dx = []; dr = []
    for cell, g in M.groupby("cell"):
        x, y = sky2pix(prog, cell, g.ra.values, g.dec.values); dx += list(np.hypot(x - g.x.values, y - g.y.values))
        r, d = pix2sky(prog, cell, g.x.values, g.y.values); dr += list(3600 * np.hypot((r - g.ra.values) * np.cos(np.radians(g.dec.values)), d - g.dec.values))
    print(prog, "sky2pix vs catalogue: median %.3f px, max %.3f px ; pix2sky: median %.4f arcsec, max %.4f arcsec (n=%d)" % (np.median(dx), np.max(dx), np.median(dr), np.max(dr), len(dx)))
    r = M.iloc[0]; print("find_cell", find_cell(prog, r.ra, r.dec), "expected", r.cell, r.x, r.y)
