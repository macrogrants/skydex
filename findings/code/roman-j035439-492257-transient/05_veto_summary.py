"""Apply the pre-registered Gaia bright-star veto (V) to tiers.csv and print real-vs-control counts.
usage: 05_veto_summary.py <field>   -> work/transients/<field>/tiers_veto.csv, counts_summary.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlib
from fields import FIELDS
from scipy.spatial import cKDTree
field = sys.argv[1]; cfg = FIELDS[field]; out = "work/transients/%s" % field
t = pd.read_csv(out + "/tiers.csv"); t["sign"] = t.sign.fillna(""); t["cls"] = t.cls.fillna("")
g = pd.read_csv(out + "/gaia.csv"); g = g[g.Gmag < 18]
gx, gy = tlib.tan_project(g.RA_ICRS, g.DE_ICRS, cfg["ra0"], cfg["dec0"])
veto = np.zeros(len(t), bool); dstar = np.full(len(t), np.inf); gstar = np.full(len(t), np.nan)
VETO_PRE = ((-5, 12, 30.0), (12, 15, 12.0), (15, 18, 4.0))      # pre-registered V
VETO_AM1 = ((-5, 12, 60.0), (12, 14, 25.0), (14, 16, 10.0), (16, 18, 4.0))   # amendment AM1
veto1 = np.zeros(len(t), bool)
for lo, hi, rad in VETO_AM1:
    m = ((g.Gmag >= lo) & (g.Gmag < hi)).values
    if m.any(): veto1 |= cKDTree(np.c_[gx[m], gy[m]]).query(np.c_[t.xi, t.eta])[0] < rad
for lo, hi, rad in VETO_PRE:
    m = ((g.Gmag >= lo) & (g.Gmag < hi)).values
    if not m.any(): continue
    d, j = cKDTree(np.c_[gx[m], gy[m]]).query(np.c_[t.xi, t.eta])
    veto |= d < rad
    upd = d < dstar; dstar = np.where(upd, d, dstar); gstar = np.where(upd, g.Gmag.values[m][j], gstar)
t["veto_star"] = veto; t["veto_star_am1"] = veto1
# AM2: large-object veto from the Roman F158 catalogues themselves
import glob
bf = out + "/big_objects.csv"
if not os.path.exists(bf):
    rows = []
    for p in cfg["progs"]:
        for f in sorted(glob.glob("work/transients/cat/%s/*_f158.parquet" % p)):
            c = pd.read_parquet(f, columns=["ra", "dec", "kron_flux", "is_extended", "fwhm"])
            rows.append(c[(c.kron_flux >= 3e5) & c.is_extended & (c.fwhm >= 1.5)])
    pd.concat(rows).to_csv(bf, index=False)
big = pd.read_csv(bf); bx, by = tlib.tan_project(big.ra, big.dec, cfg["ra0"], cfg["dec0"])
t["d_big"] = cKDTree(np.c_[bx, by]).query(np.c_[t.xi, t.eta])[0] if len(big) else np.inf
t["veto_big"] = t.d_big < 45.0
t["keep_am"] = ~(t.veto_star | t.veto_star_am1 | t.veto_big)
# nearest Gaia star of any mag<18 (for information)
d, j = cKDTree(np.c_[gx, gy]).query(np.c_[t.xi, t.eta]); t["d_gaia18"] = d; t["g_gaia18"] = g.Gmag.values[j]
t.to_csv(out + "/tiers_veto.csv", index=False)
s = t.groupby(["channel", "kind", "comparison", "sign"]).apply(lambda a: pd.Series(dict(
    tier1=int((a.tier == 1).sum()), tier1_vetoed=int(((a.tier == 1) & a.veto_star).sum()), tier1_kept=int(((a.tier == 1) & ~a.veto_star).sum()),
    tier1_kept_A=int(((a.tier == 1) & ~a.veto_star & (a.cls == "A")).sum()),
    tier1_keptAM=int(((a.tier == 1) & a.keep_am).sum()), tier1_keptAM_A=int(((a.tier == 1) & a.keep_am & (a.cls == "A")).sum()), tier2_keptAM=int(((a.tier == 2) & a.keep_am).sum()),
    tier2=int((a.tier == 2).sum()), tier2_kept=int(((a.tier == 2) & ~a.veto_star).sum()),
    tier2_kept_A=int(((a.tier == 2) & ~a.veto_star & (a.cls == "A")).sum())))).reset_index()
s.to_csv(out + "/counts_summary.csv", index=False)
pd.set_option("display.width", 250); print(s.to_string())
